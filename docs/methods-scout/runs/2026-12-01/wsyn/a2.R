suppressMessages(library(wsyn)); library(jsonlite); set.seed(20261201)
args<-commandArgs(TRUE); seg<-if(length(args)) args[1] else "full"
W<-read.csv("out/weekly_panel.csv"); W$date<-as.Date(W[,1])
if(seg=="pre2020") W<-W[W$date<=as.Date("2019-12-31"),]
if(seg=="post2020") W<-W[W$date>=as.Date("2020-01-01"),]
lg<-function(x) log(x+1)
fails<-rbind(Treasury=lg(W$FTD_USTET+W$FTD_UST), Agency=lg(W$FTD_FGEM+W$FTD_FGM), Corporate=lg(W$FTD_CS), OtherMBS=lg(W$FTD_OM))
tri<-rbind(lg(W$TRIV1_TV_T), lg(W$TRIV1_TV_AG), lg(W$TRIV1_TV_CORD), lg(W$TRIV1_TV_O))
tt<-1:ncol(fails)
cf<-cleandat(fails,tt,3)$cdat; ctr<-cleandat(tri,tt,3)$cdat
bands<-list(short_4_12w=c(4,12),medium_12_52w=c(12,52),long_52_156w=c(52,156))
smax<-min(156, floor(ncol(fails)/3))
out<-list(seg=seg,n_weeks=ncol(fails),scale_max=smax)
# spatial coherence fails vs tri-party across the 4 classes
ch<-coh(cf,ctr,tt,norm="powall",sigmethod="fast",nrand=1000,scale.max.input=smax)
for(b in names(bands)){ bb<-bands[[b]]; if(bb[1]>=smax) next; bb[2]<-min(bb[2],smax); ch<-bandtest(ch,bb)}
out$coh_bandp<-ch$bandp
# wavelet linear model, response fails, predictor tri-party
dat<-list(fails=cf,tri=ctr)
m<-wlm(dat,tt,resp=1,pred=2,norm="powall",scale.max.input=smax)
se<-syncexpl(m)
fr<-list()
for(b in names(bands)){ bb<-bands[[b]]; if(bb[1]>=smax) next; bb[2]<-min(bb[2],smax)
  s<-se[se$timescales>=bb[1] & se$timescales<=bb[2],]
  fr[[b]]<-as.list(round(100*colMeans(s[,-1])/mean(s$sync),3)); fr[[b]]$mean_sync<-mean(s$sync)}
out$syncexpl_pct<-fr
dt<-tryCatch({ t1<-wlmtest(m,drop="tri",sigmethod="aaft",nrand=1000)
  for(b in names(bands)){ bb<-bands[[b]]; if(bb[1]>=smax) next; bb[2]<-min(bb[2],smax); t1<-bandtest(t1,bb)}; t1$bandp},
  error=function(e) paste("wlmtest error:",conditionMessage(e)))
out$wlmtest_drop_tri<-dt
# synchrony (wmf) of fails and of tri-party by band, time-averaged
wf<-wmf(cf,tt,scale.max.input=smax); wt2<-wmf(ctr,tt,scale.max.input=smax)
out$wmf_band<-lapply(bands,function(bb){bb[2]<-min(bb[2],smax); i<-wf$timescales>=bb[1]&wf$timescales<=bb[2]; c(fails=mean(Mod(wf$values[,i]),na.rm=T),tri=mean(Mod(wt2$values[,i]),na.rm=T))})
write(toJSON(out,auto_unbox=TRUE,digits=6,pretty=TRUE),paste0("out/a2_",seg,".json"))
if(seg=="full"){ write.csv(data.frame(timescales=se$timescales,se[,-1]),"out/a2_syncexpl_full.csv",row.names=F)
  pr<-predsync(m); saveRDS(list(wmf=wf,pred=pr),"out/a2_full_wmf_pred.rds")
  write.csv(data.frame(Mod(wf$values)),"out/a2_wmf_fails_mod.csv",row.names=F); write.csv(data.frame(Mod(pr$values)),"out/a2_predsync_mod.csv",row.names=F); write.csv(data.frame(ts=wf$timescales),"out/a2_ts.csv",row.names=F)}
cat("done",seg,"\n")
