suppressMessages(library(douconca)); library(jsonlite)
s <- fromJSON("out/a2_summary_500.json")
for (book in c("Corning_mock","MorganStanley_mock")) {
  Y <- read.csv(file.path("out",book,"Y.csv"), row.names=1, check.names=FALSE)
  Z <- read.csv(file.path("out",book,"parity_z.csv"), row.names=1)
  E <- data.frame(year=as.numeric(rownames(Y)))
  for (j in 1:3) {
    m <- dc_CA(formulaEnv=~year, formulaTraits=as.formula(paste0("~z",j)), response=Y, dataEnv=E, dataTraits=Z, divideBySiteTotals=FALSE, verbose=FALSE)
    rpy <- s[[book]]$parity_r_python[j]
    cat(sprintf("%s z%d: douconca sqrt(eig) %.12f  python |r| %.12f  diff %.2e\n", book, j, sqrt(m$eigenvalues[1]), abs(rpy), sqrt(m$eigenvalues[1])-abs(rpy)))
  }
}
