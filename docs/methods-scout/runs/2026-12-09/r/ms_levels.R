suppressMessages(library(douconca))
for (book in c("Corning_mock","MorganStanley_mock")) {
od <- file.path("out", book)
Y <- read.csv(file.path(od,"Y.csv"), row.names=1, check.names=FALSE)
T <- read.csv(file.path(od,"traits.csv"), row.names=1, stringsAsFactors=TRUE); names(T)[names(T)=="function"] <- "function."
E <- read.csv(file.path(od,"env.csv")); E$t1 <- poly(E$year,2)[,1]; E$t2 <- poly(E$year,2)[,2]
L <- ~ segment + function. + stated_cost_type + stated_discretionary + stated_intent + zbb_bucket + region + union_share
for (nm in c("L","X")) {
 f <- if (nm=="L") L else as.formula(paste("~", paste0("X",1:10, collapse="+")))
 m <- dc_CA(formulaEnv=~t1+t2, formulaTraits=f, response=Y, dataEnv=E, dataTraits=T, divideBySiteTotals=FALSE, verbose=FALSE)
 set.seed(20261209); a <- anova(m, by="axis")
 cat(book, nm, "species p:", a$species[1:2,"Pr(>F)"], " site p:", a$sites[1:2,"Pr(>F)"], " max:", a$maxP[1:2,"Pr(>F)"], " eig:", m$eigenvalues[1:2], "\n")
}}
