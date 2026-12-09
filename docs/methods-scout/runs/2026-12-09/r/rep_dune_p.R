suppressMessages({library(douconca)})
data("dune_trait_env"); abun <- dune_trait_env$comm[, -1]; e <- dune_trait_env$envir; tr <- dune_trait_env$traits
e$Moisture <- e$Moist; e$Management <- e$Mag
me <- dc_CA(formulaEnv = ~ Moisture + Management, formulaTraits = ~ F + R + N + L, response = abun, dataEnv = e, dataTraits = tr, verbose = FALSE)
mfn <- dc_CA(formulaEnv = ~ Moisture + Management, formulaTraits = ~ SLA + Height + LDMC + Seedmass + Lifespan, response = abun, dataEnv = e, dataTraits = tr, verbose = FALSE)
set.seed(20261209); print(anova(me, by="axis")$maxP); set.seed(20261209); print(anova(mfn, by="axis")$maxP)
