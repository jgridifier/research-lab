suppressMessages({library(douconca); library(vegan)})
args <- commandArgs(TRUE); book <- args[1]; od <- file.path("out", book)
Y <- read.csv(file.path(od,"Y.csv"), row.names=1, check.names=FALSE)
T <- read.csv(file.path(od,"traits.csv"), row.names=1, stringsAsFactors=TRUE)
E <- read.csv(file.path(od,"env.csv")); E$t1 <- poly(E$year,2)[,1]; E$t2 <- poly(E$year,2)[,2]
stopifnot(all(colnames(Y)==rownames(T)))
L <- ~ segment + function. + stated_cost_type + stated_discretionary + stated_intent + zbb_bucket + region + union_share
names(T)[names(T)=="function"] <- "function."
X <- as.formula(paste("~", paste0("X",1:10, collapse="+")))
LX <- as.formula(paste("~ segment + function. + stated_cost_type + stated_discretionary + stated_intent + zbb_bucket + region + union_share +", paste0("X",1:10, collapse="+")))
fit <- function(ft, env=~t1+t2, Yx=Y, Ex=E) dc_CA(formulaEnv=env, formulaTraits=ft, response=Yx, dataEnv=Ex, dataTraits=T, divideBySiteTotals=FALSE, verbose=FALSE)
cca_env <- cca(as.matrix(Y)/rowSums(Y) ~ t1 + t2, data=E)
cat("CCA(env only) constrained inertia:", sum(cca_env$CCA$eig), " total inertia:", cca_env$tot.chi, "\n")
res <- list()
for (nm in c("L","X","LX")) {
  m <- fit(get(nm)); ev <- m$eigenvalues
  cat(nm, "eig:", round(ev,5), " sum:", round(sum(ev),5), "\n"); res[[nm]] <- m
}
cat("ratio LX/L:", sum(res$LX$eigenvalues)/sum(res$L$eigenvalues), " X/L:", sum(res$X$eigenvalues)/sum(res$L$eigenvalues), "\n")
set.seed(20261209); aX <- anova(res$X, by="axis"); print(aX$maxP)
set.seed(20261209); aL <- anova(res$L, by="axis"); print(aL$maxP)
set.seed(20261209); aLX <- anova(res$LX, by="axis"); print(aLX$maxP)
# A3: species scores from LX model
m <- res$LX
sc <- scores(m, display="all", choices=1:2, scaling="sym"); print(names(sc)); print(dim(sc$species)); print(dim(sc$constraints_species))
out <- data.frame(program_id=rownames(T), snc1=sc$species[,1], snc2=sc$species[,2], lc1=sc$constraints_species[,1], lc2=sc$constraints_species[,2])
write.csv(out, file.path(od,"dcca_species_scores.csv"), row.names=FALSE)
print(sc$constraints_sites)
rt <- sc$regression_traits; write.csv(rt, file.path(od,"dcca_trait_regr.csv"))
ct <- sc$correlation_traits; write.csv(ct, file.path(od,"dcca_trait_cor.csv"))
cs <- sc$constraints_sites; write.csv(cs, file.path(od,"dcca_site_lc.csv"))
# A4: leave-one-year-out stability of axis-1 regression weights (standardized)
full <- ct[,"dcCA1"]
loyo <- c()
for (i in seq_len(nrow(Y))) {
  Yi <- Y[-i,]; keep <- colSums(Yi)>0
  Ei <- E[-i,]; Ei$t1 <- poly(Ei$year,2)[,1]; Ei$t2 <- poly(Ei$year,2)[,2]
  Ti <- T[keep,]
  mi <- dc_CA(formulaEnv=~t1+t2, formulaTraits=LX, response=Yi[,keep], dataEnv=Ei, dataTraits=Ti, divideBySiteTotals=FALSE, verbose=FALSE)
  ri <- scores(mi, display="all", choices=1:2)$correlation_traits[,"dcCA1"]
  common <- intersect(names(full), names(ri))
  r <- cor(full[common], ri[common], use="complete.obs"); loyo <- c(loyo, abs(r))
  top <- names(sort(-abs(full)))[1:5]; top <- intersect(top, names(ri))
  cat(sprintf("drop %d: |cor| %.3f  top5 sign agree %d/%d  eig1 %.5f\n", E$year[i], abs(r), sum(sign(full[top])*sign(r)==sign(ri[top])), length(top), mi$eigenvalues[1]))
}
cat("LOYO median |cor|:", median(loyo), "\n")
