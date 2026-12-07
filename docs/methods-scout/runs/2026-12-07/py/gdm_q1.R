# GDM on Q1.4 per PREREG.md (2026-12-07). Seed 20261207.
suppressMessages({library(gdm); library(vegan); library(jsonlite); library(parallel)})
set.seed(20261207)
p <- read.csv('out/panel.csv'); n <- nrow(p)
S <- as.matrix(p[,grep('^s_',names(p))])
BC <- as.matrix(vegdist(S, 'bray'))
PRED <- c('pb','rr','fails','rate')
mk <- function(idx, site, bc=BC) {
  s <- site[idx,]; s$site <- seq_along(idx)
  formatsitepair(cbind(site=seq_along(idx), bc[idx,idx]), bioFormat=3, XColumn='x', YColumn='y', siteColumn='site', predData=s[,c('site','x','y',intersect(PRED,names(s)))])
}
site0 <- data.frame(x=p$t, y=0, pb=p$pb, rr=p$rr, fails=p$fails, rate=p$rate)
fitx <- function(site, idx=1:n, drop=NULL) {
  s <- site[, setdiff(names(site), drop), drop=FALSE]
  m <- tryCatch(gdm(mk(idx, s), geo=TRUE), error=function(e) NULL)
  if (is.null(m)) return(list(expl=NA, m=NULL)); list(expl=m$explained, m=m)
}
csum <- function(m){ k <- m$splines; cs <- cumsum(c(0,k)); setNames(sapply(seq_along(k), function(i) sum(m$coefficients[(cs[i]+1):cs[i+1]])), m$predictors)}
R <- list()
# ---- A5 home-field reproduction
data(southwest)
sppTab <- southwest[, c("species","site","Long","Lat")]; envTab <- southwest[, c(2:ncol(southwest))]
gt <- formatsitepair(bioData=sppTab, bioFormat=2, XColumn="Long", YColumn="Lat", sppColumn="species", siteColumn="site", predData=envTab)
g1 <- gdm(gt, geo=TRUE)
R$A5 <- list(n_pairs=nrow(gt), expl=g1$explained, intercept=g1$intercept, nulldev=g1$nulldeviance, gdmdev=g1$gdmdeviance,
             csum=as.list(round(csum(g1),3)), target=list(expl=80.208, intercept=0.277, bio19=1.809))
cat('A5', g1$explained, g1$intercept, csum(g1)['bio19'], '\n')
# ---- A1
F <- fitx(site0); m0 <- F$m
imp <- sapply(PRED, function(v) F$expl - fitx(site0, drop=v)$expl)
impT <- { s<-site0; s$x <- 0; F$expl - (function(){m<-tryCatch(gdm(mk(1:n,s),geo=FALSE),error=function(e)NULL); if(is.null(m)) NA else m$explained})() }
R$A1 <- list(n_sites=n, n_pairs=n*(n-1)/2, expl=F$expl, intercept=m0$intercept, csum=as.list(csum(m0)), importance_pts=as.list(imp), importance_time_pts=impT,
             bc_mean=mean(BC[upper.tri(BC)]), bc_max=max(BC))
nullfun <- function(v, type, B, site=site0) {
  base <- F$expl
  if (!identical(site, site0)) base <- fitx(site)$expl
  obs <- base - fitx(site, drop=v)$expl
  ks <- if (type=='shift') sample(12:(n-12), B, replace=TRUE) else NULL
  nul <- unlist(mclapply(1:B, function(b){ s <- site
     if (type=='perm') s[[v]] <- sample(s[[v]]) else s[[v]] <- s[[v]][((0:(n-1)+ks[b]) %% n)+1]
     fitx(s)$expl - fitx(s, drop=v)$expl }, mc.cores=8, mc.set.seed=TRUE))
  list(obs=obs, p=(1+sum(nul>=obs, na.rm=TRUE))/(1+sum(!is.na(nul))), null_q95=unname(quantile(nul,.95,na.rm=TRUE)))
}
RNGkind("L'Ecuyer-CMRG"); set.seed(20261207)
R$A1$nulls <- list()
for (v in c('pb','rr')) for (ty in c('perm','shift')) { r <- nullfun(v, ty, 199); R$A1$nulls[[paste(v,ty,sep='_')]] <- r; cat('A1', v, ty, unlist(r), '\n') }
R$A1$promising_pb <- (imp['pb']>=2) && (R$A1$nulls$pb_shift$p<=0.05)
R$A1$promising_rr <- (imp['rr']>=2) && (R$A1$nulls$rr_shift$p<=0.05)
# splines for figures
sp <- isplineExtract(m0); write.csv(data.frame(sp$x, check.names=FALSE), 'out/ispline_x.csv', row.names=FALSE); write.csv(data.frame(sp$y, check.names=FALSE), 'out/ispline_y.csv', row.names=FALSE)
# ---- A1b threshold scan on every non-time predictor with nonzero spline
thr <- list()
for (v in PRED) { x <- sp$x[,v]; y <- sp$y[,v]; tot <- max(y)-min(y); if (tot<=0) { thr[[v]] <- list(total=0); next }
  rng <- max(x)-min(x); grid <- seq(min(x), max(x), by=if (v=='rate') 0.01 else rng/400); fy <- approx(x,y,grid,rule=2)$y
  best <- list(share=0); w <- 0.30*rng
  for (a in grid) { b <- a+w; if (b>max(x)+1e-12) break; sh <- (approx(grid,fy,b,rule=2)$y-approx(grid,fy,a,rule=2)$y)/tot; if (sh>best$share) best <- list(share=sh, lo=a, hi=b) }
  thr[[v]] <- c(list(total=tot), best, list(threshold=best$share>=0.60)) }
R$A1b <- thr
# ---- A2 stability
h1 <- which(substr(p$month,1,4) <= '2021'); h2 <- which(substr(p$month,1,4) >= '2022')
fh <- function(idx){ m <- suppressWarnings(gdm(mk(idx, site0), geo=TRUE)); if (is.null(m)) return(list(expl=NA, failed=TRUE)); list(expl=m$explained, intercept=m$intercept, csum=as.list(csum(m)), failed=FALSE) }
R$A2 <- list(h1=c(list(range=range(p$month[h1])), fh(h1)), h2=c(list(range=range(p$month[h2])), fh(h2)))
top <- function(cs){ if (is.null(cs)) return(NA); cs <- unlist(cs); cs <- cs[names(cs)!='Geographic']; names(cs)[which.max(cs)] }
R$A2$top_h1 <- top(R$A2$h1$csum); R$A2$top_h2 <- top(R$A2$h2$csum); R$A2$stable <- isTRUE(R$A2$top_h1==R$A2$top_h2)
roll <- list(); st <- seq(1, n-35, by=6)
for (s0 in st) { idx <- s0:(s0+35); r <- tryCatch(fh(idx), error=function(e) list(expl=NA)); roll[[length(roll)+1]] <- c(list(start=p$month[s0], end=p$month[s0+35]), r) }
R$A2$rolling <- roll
# ---- A3a partial Mantel + MRM, site-perm vs circular shift
dpb <- as.matrix(dist(p$pb)); dt <- as.matrix(dist(p$t)); drr <- as.matrix(dist(p$rr)); dra <- as.matrix(dist(p$rate)); dfa <- as.matrix(dist(p$fails))
pm <- mantel.partial(as.dist(BC), as.dist(dpb), as.dist(dt), permutations=999)
ut <- upper.tri(BC)
mrm_t <- function(pbv){ D <- as.matrix(dist(pbv)); coef(summary(lm(BC[ut] ~ D[ut] + dt[ut] + drr[ut] + dra[ut] + dfa[ut])))[2, c(1,3)] }
obs <- mrm_t(p$pb)
ks <- sample(12:(n-12), 999, replace=TRUE)
pm_shift <- sapply(ks, function(k) { v <- p$pb[((0:(n-1)+k)%%n)+1]; mantel.partial(as.dist(BC), dist(v), as.dist(dt), permutations=0)$statistic })
mrm_perm <- sapply(1:999, function(b) mrm_t(sample(p$pb))[1]); mrm_shift <- sapply(ks, function(k) mrm_t(p$pb[((0:(n-1)+k)%%n)+1])[1])
R$A3a <- list(partial_mantel_r=unname(pm$statistic), partial_mantel_p_siteperm=pm$signif,
  partial_mantel_p_shift=(1+sum(abs(pm_shift)>=abs(pm$statistic)))/1000,
  mrm_coef=unname(obs[1]), mrm_naive_t=unname(obs[2]), mrm_naive_p=2*pt(-abs(obs[2]), df=sum(ut)-6),
  mrm_p_siteperm=(1+sum(abs(mrm_perm)>=abs(obs[1])))/1000, mrm_p_shift=(1+sum(abs(mrm_shift)>=abs(obs[1])))/1000)
cat('A3a', unlist(R$A3a), '\n')
# ---- A3b GDM walk-forward predictions of BC(t, t-12)
test <- which(p$month >= '2022-01'); wf <- data.frame()
for (t in test) { tr <- 1:(t-1); m <- suppressWarnings(gdm(mk(tr, site0), geo=TRUE))
  pair <- mk(c(t-12, t), site0); pr <- if (is.null(m)) NA else predict(m, pair)
  wf <- rbind(wf, data.frame(month=p$month[t], y=BC[t, t-12], gdm=pr, expl=if (is.null(m)) NA else m$explained)) }
write.csv(wf, 'out/a3b_gdm.csv', row.names=FALSE)
# ---- A4 size study
step_sd <- sd(diff(p$pb)); RNGkind("L'Ecuyer-CMRG"); set.seed(20261208)
t0 <- Sys.time()
A4 <- t(sapply(1:200, function(i){ s <- site0; s$pb <- p$pb[1] + cumsum(c(0, rnorm(n-1, 0, step_sd)))
  c(perm=nullfun('pb','perm',99,s)$p, shift=nullfun('pb','shift',99,s)$p) }))
R$A4 <- list(step_sd=step_sd, reps=200, B=99, rej_perm=mean(A4[,'perm']<=0.05), rej_shift=mean(A4[,'shift']<=0.05),
             anti_conservative_perm=mean(A4[,'perm']<=0.05)>0.10, calibrated_shift=(mean(A4[,'shift']<=0.05)>=0.02 && mean(A4[,'shift']<=0.05)<=0.08),
             secs=as.numeric(difftime(Sys.time(),t0,units='secs')))
cat('A4', unlist(R$A4), '\n')
# ---- A6 timing
tm <- function(expr) median(sapply(1:3, function(i) system.time(expr)[['elapsed']]))
R$A6 <- list(n92=tm(gdm(mk(1:n, site0), geo=TRUE)))
for (N in c(500, 1000)) { Z <- matrix(runif(N*5), N, 5); comm <- matrix(rpois(N*30, exp(Z %*% matrix(rnorm(150),5,30))), N, 30)+0
  bcN <- as.matrix(vegdist(comm+1e-9, 'bray')); sN <- data.frame(site=1:N, x=runif(N), y=runif(N), Z); names(sN)[4:8] <- paste0('z',1:5)
  tb <- formatsitepair(cbind(site=1:N, bcN), bioFormat=3, XColumn='x', YColumn='y', siteColumn='site', predData=sN)
  R$A6[[paste0('n',N)]] <- tm(gdm(tb, geo=TRUE)); R$A6[[paste0('pairs',N)]] <- nrow(tb) }
R$A6$nproc <- detectCores(); R$session <- paste(R.version.string, 'gdm', as.character(packageVersion('gdm')), 'vegan', as.character(packageVersion('vegan')))
write(toJSON(R, auto_unbox=TRUE, digits=NA, pretty=TRUE), 'out/gdm_results.json')
cat('done\n')
