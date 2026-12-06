suppressMessages(library(wsyn)); library(jsonlite); set.seed(20261202)
M<-read.csv("out/monthly_panel.csv",check.names=FALSE)
lg<-function(x) log(x+1)
fails<-rbind(lg(M$FTD_USTET+M$FTD_UST), lg(M$FTD_FGEM+M$FTD_FGM), lg(M$FTD_CS), lg(M$FTD_OM))
tri<-rbind(lg(M$TRIV1_TV_T), lg(M$TRIV1_TV_AG), lg(M$TRIV1_TV_CORD), lg(M$TRIV1_TV_O))
pf<-matrix(rep(lg(M[["Secured_Prime Broker"]]),each=4),nrow=4)
tt<-1:ncol(fails); cf<-cleandat(fails,tt,3)$cdat; ctr<-cleandat(tri,tt,3)$cdat; cpf<-cleandat(pf,tt,3)$cdat
bands<-list(m3_6=c(3,6),m6_12=c(6,12),m12_36=c(12,36)); smax<-36
out<-list(n_months=ncol(fails),first=M[1,1],last=M[nrow(M),1])
dat<-list(fails=cf,pf=cpf,tri=ctr)
m<-wlm(dat,tt,resp=1,pred=2:3,norm="powall",scale.max.input=smax)
se<-syncexpl(m); fr<-list()
for(b in names(bands)){ bb<-bands[[b]]; s<-se[se$timescales>=bb[1]&se$timescales<=bb[2],]
  fr[[b]]<-as.list(round(100*colMeans(s[,-1])/mean(s$sync),3))}
out$syncexpl_pct<-fr
for(dr in c("pf","tri")){ t1<-wlmtest(m,drop=dr,sigmethod="aaft",nrand=1000)
  for(b in names(bands)) t1<-bandtest(t1,bands[[b]]); out[[paste0("drop_",dr)]]<-t1$bandp }
ch<-coh(cf,cpf,tt,norm="powall",sigmethod="fast",nrand=1000,scale.max.input=smax); for(b in names(bands)) ch<-bandtest(ch,bands[[b]]); out$coh_fails_pf<-ch$bandp
write(toJSON(out,auto_unbox=TRUE,digits=6,pretty=TRUE),"out/a2b_monthly.json"); cat("done\n")
