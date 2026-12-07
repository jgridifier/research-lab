suppressMessages({library(gdm); library(vegan); library(jsonlite)}); set.seed(20261207)
p <- read.csv('out/panel.csv'); n <- nrow(p); BC <- as.matrix(vegdist(as.matrix(p[,grep('^s_',names(p))]),'bray'))
s <- data.frame(site=1:n, x=p$t, y=0, pb=p$pb, rr=p$rr, fails=p$fails, rate=p$rate)
tb92 <- formatsitepair(cbind(site=1:n, BC), bioFormat=3, XColumn='x', YColumn='y', siteColumn='site', predData=s)
tm <- function(f) median(sapply(1:3, function(i) system.time(f())[['elapsed']]))
R <- list(n92=tm(function() gdm(tb92, geo=TRUE)), pairs92=nrow(tb92))
for (N in c(500, 1000)) { Z <- matrix(runif(N*5), N, 5); comm <- matrix(rpois(N*30, exp(Z %*% matrix(rnorm(150),5,30))), N, 30)
  bcN <- as.matrix(vegdist(comm+1e-9, 'bray')); sN <- data.frame(site=1:N, x=runif(N), y=runif(N), Z); names(sN)[4:8] <- paste0('z',1:5)
  tf <- system.time(tb <- formatsitepair(cbind(site=1:N, bcN), bioFormat=3, XColumn='x', YColumn='y', siteColumn='site', predData=sN))[['elapsed']]
  R[[paste0('n',N)]] <- tm(function() gdm(tb, geo=TRUE)); R[[paste0('pairs',N)]] <- nrow(tb); R[[paste0('format_s',N)]] <- tf }
# full A1 pipeline cost: one fit + 4 drop fits + 4x199 null fits x2
R$note <- 'median of 3 elapsed seconds, single thread, gdm 1.6.0-7'
write(toJSON(R, auto_unbox=TRUE, digits=NA, pretty=TRUE), 'out/a6_timing.json'); print(unlist(R))
