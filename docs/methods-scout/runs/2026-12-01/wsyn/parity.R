suppressMessages(library(wsyn)); W<-read.csv("out/weekly_panel.csv"); fc<-grep("^FT",names(W),value=TRUE)
X<-t(log(as.matrix(W[,fc])+1)); tt<-1:ncol(X); cd<-cleandat(X,tt,clev=3)$cdat
write.table(cd,"out/parity_cd_r.csv",sep=",",row.names=F,col.names=F)
w<-wpmf(cd,tt,scale.min=2,scale.max.input=156); v<-w$values
write.table(Re(v),"out/parity_wpmf_re.csv",sep=",",row.names=F,col.names=F); write.table(Im(v),"out/parity_wpmf_im.csv",sep=",",row.names=F,col.names=F)
m<-wmf(cd,tt,scale.min=2,scale.max.input=156)$values
write.table(Mod(m),"out/parity_wmf_mod.csv",sep=",",row.names=F,col.names=F)
write.table(w$timescales,"out/parity_ts.csv",sep=",",row.names=F,col.names=F)
st<-system.time(for(i in 1:20) wpmf(cd,tt,scale.min=2,scale.max.input=156)); cat(st[3]/20)