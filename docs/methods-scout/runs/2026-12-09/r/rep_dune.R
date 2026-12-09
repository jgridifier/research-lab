suppressMessages({library(douconca); library(vegan)})
cat("douconca", as.character(packageVersion("douconca")), " vegan", as.character(packageVersion("vegan")), "\n")
data("dune_trait_env")
abun <- dune_trait_env$comm[, -1]
env <- dune_trait_env$envir; tr <- dune_trait_env$traits
Y <- abun/rowSums(abun)
for (mf in c("num","fac")) {
  e <- env; e$Moisture <- if (mf=="num") e$Moist else factor(e$Moist); e$Management <- e$Mag
  c2 <- cca(Y ~ Moisture + Management, data = e); c5 <- cca(Y ~ A1 + Moisture + Management + Use + Manure, data = e)
  cat(sprintf("Moisture %s: CCA(Moist+Mag) %.4f  CCA(all5) %.4f  ratio %.3f\n", mf, sum(c2$CCA$eig), sum(c5$CCA$eig), sum(c2$CCA$eig)/sum(c5$CCA$eig)))
  me <- dc_CA(formulaEnv = ~ Moisture + Management, formulaTraits = ~ F + R + N + L, response = abun, dataEnv = e, dataTraits = tr, verbose = FALSE)
  mfn <- dc_CA(formulaEnv = ~ Moisture + Management, formulaTraits = ~ SLA + Height + LDMC + Seedmass + Lifespan, response = abun, dataEnv = e, dataTraits = tr, verbose = FALSE)
  cat(sprintf("  dcCA eco sum eig %.4f ; functional %.4f\n", sum(me$eigenvalues), sum(mfn$eigenvalues)))
  print(round(me$eigenvalues,4)); print(round(mfn$eigenvalues,4))
  if (mf=="fac") { set.seed(20261209); print(anova(me, by="axis")); set.seed(20261209); print(anova(mfn, by="axis")) }
}
