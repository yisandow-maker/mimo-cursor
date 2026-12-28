// Offline guide frame indexes into the Mac body sheets and the shared cursor atlas.
static const int guideTools[]={0,2,3,5,14,1,4,6,7,15,16,8,9,10,11,12,13};
static int guideCount(int pet,int page){return page?17:actionCount[pet];}
static int guideID(int pet,int page,int i){return page?guideTools[i]:petGallery[pet][i];}
static int guideFrame(int pet,int page,int id,long long t){
    int dog=petPlush[pet];
    if(page){
        int n=id==0?0:id==2?1:id==3?2:id==14?3:-1;
        return (dog?120:0)+(n<0?96+id:24*n+(int)(t*60/(id==14?4000:3000)%24));
    }
    if(petTug[pet]&&id==13){
        int u=(int)(t%2600);
        return SlideStart+slideFrame(u<2316?u:2599-u);
    }
    if(manualOnly[pet][id])return prankFrame(id-16,t%(PrankDuration+180));
    if(id>=19){
        int dt=(int)(t%3300);
        if(dt<624)return extraFrame(id-16,0,dt/52);
        if(dt<2544)return extraFrame(id-16,1,(dt-624)/petTimes[pet][id]%12);
        return extraFrame(id-16,2,dt<2856?(dt-2544)/26:11);
    }
    if(id==18){
        Motion m={.dog=dog,.catRest=petRest[pet]&&!dog};
        int k=(int)(t%1630/16);
        return jumpStart(&m)+(k>59?59:k);
    }
    if(id>=16){
        int dt=(int)(t%3300),r=id-16;
        if(dt<624)return 312+12*r+dt/52;
        if(dt<2544)return dog&&!r?408+(dt-624)/40:288+12*r+(dt-624)/160;
        return 336+12*r+(dt<2856?(dt-2544)/26:11);
    }
    if(id==15&&petChase[pet])return 360+(int)(t/16%48);
    if(id==1)return walkFrame((int)(t/1584%4),(int)(t*4/durations[1]%48));
    if(id==2)return 240+(int)(t*4/durations[2]%48);
    return id*12+(int)(t/durations[id]%12);
}
