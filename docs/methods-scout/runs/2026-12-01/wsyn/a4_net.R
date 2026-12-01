suppressMessages(library(wsyn)); library(jsonlite); set.seed(20261201)
W<-read.csv("out/weekly_panel.csv"); fc<-grep("^FT",names(W),value=TRUE); tc<-c("TRIV1_TV_T","TRIV1_TV_AG","TRIV1_TV_CORD","TRIV1_TV_O")
X<-t(log(as.matrix(W[,c(fc,tc)])+1)); rownames(X)<-c(fc,c("TRI_T","TRI_AG","TRI_CORD","TRI_O")); tt<-1:ncol(X)
cd<-cleandat(X,tt,3)$cdat
coords<-data.frame(X=seq_len(nrow(cd)),Y=rep(0,nrow(cd)))
bands<-list(short_4_12w=c(4,12),medium_12_52w=c(12,52),long_52_156w=c(52,156))
out<-list(nodes=rownames(cd))
for(b in names(bands)){
  cl<-clust(cd,tt,coords,method="ReXWT",tsrange=bands[[b]],nsurrogs=100,scale.max.input=156)
  mem<-cl$clusters[[length(cl$clusters)]]
  out[[b]]<-list(membership=as.integer(mem),modularity=cl$modres[[length(cl$modres)]]$totQ,
                 adj=round(cl$adj,4))
}
write(toJSON(out,auto_unbox=TRUE,digits=6,pretty=TRUE),"out/a4_net.json"); cat("done\n")
