uniform sampler3D waves;
uniform sampler2D tidal, writing, reflection;
uniform float strokeTime;
uniform vec4 seaState; // beach, advancing tide, wave energy, macro detail
const vec2 pageSize=vec2(4.62,1.54);

vec4 tide(vec2 xz) {
    if(seaState.x<.5) return vec4(99.);
    if(seaState.y<.5) {
        float line=-1.21+.345*cos(t*1.165+.35*sin(2.767*xz.x));
        line+=.138*sin(3.31*xz.x+.82*t)+.087*cos(5.61*xz.x-.319*t);
        return vec4(line,-.2,line+.134,.21);
    }
    float row=30.*(t-(t<200.?47.:276.));
    vec2 sz=vec2(textureSize(tidal,0));
    return textureLod(tidal,vec2(.5+xz.x/24.,row/sz.y)+.5/sz,0.);
}

vec4 waveField(vec2 p, float lod) {
    float u=t*.749;
    vec4 a=textureLod(waves,vec3(p/9.83,t/13.4),lod);
    vec4 b=textureLod(waves,vec3(spin(.583)*p/3.74+.167,t/8.94),lod+.614);
    vec4 c=textureLod(waves,vec3(spin(-.671)*p/.923+.23,u/3.23),lod+1.61);
    vec2 normal=a.yz+.593*(spin(-.583)*b.yz)+.289*(spin(.671)*c.yz);
    return vec4(1.54*a.x+.473*b.x+.054*c.x,normal,.593*a.w+.412*b.w+.24*c.w);
}

float cutSand(vec2 point, float erased) {
    if(t<57.414 || t>71.6) return .0;
    vec2 p=point/pageSize+.5;
    if(any(greaterThan(abs(p-.5),vec2(.5)))) return .0;
    vec2 sampleInk=textureLod(writing,p,.0).rg;
    float written=strokeTime+.006*smoothstep(61.627,61.719,t);
    float mark=invstep(written-.0024,written+.003,sampleInk.y/max(.0001,sampleInk.x));
    return mark*sampleInk.x*(1.-erased);
}

vec3 sand(vec2 point,vec3 view,float wet,float erased,float visible,float footprint) {
    vec2 xz=point;
    vec3 fine=textureLod(randomMap,xz*.83,max(0.,log2(footprint*389.))).rgb;
    float speck=noise(xz*256.);
    vec2 coarseXZ=xz*1.777;
    float swell=fbm(coarseXZ);
    float iron=fbm((point+1.27*swell)*21.6);
    float shell=smoothstep(.786,.873,iron);
    vec3 quartz=mix(vec3(.203,.132,.083),vec3(.647,.484,.287),.671*swell+.329*iron);
    quartz=mix(quartz,vec3(.931,.838,.737),shell);
    quartz*=mix(vec3(.91,1.,1.18),vec3(.418,.434,.46),wet);
    float stamp=cutSand(xz,erased);
    vec2 r=vec2(.0061,.0);
    float east=cutSand(xz+r.xy,erased),west=cutSand(xz-r.xy,erased);
    float north=cutSand(xz-r.yx,erased),south=cutSand(xz+r.yx,erased);
    vec2 slope=vec2(east-west,south-north)*1.6;
    float rim=max(.0,.37*(east+west+south+north)-stamp);
    vec3 n=normalize(vec3(slope.x,1.,slope.y)+vec3(.472,.09,.544)*(fine-.5));
    vec3 key=direct*visible;
    vec3 light=skylight*.636+key*(.071+.683*sat(dot(n,sun)));
    float pit=1.-.85*stamp;
    vec3 c=quartz*light*pit*(.221+.817*fine.x+.381*speck);
    for(int i=0;i<lampCount;i++) {
        vec3 from;
        vec3 flux=lampLight(i,vec3(point.x,.0,point.y),from);
        c+=flux*quartz*sat(dot(n,from));
    }
    c+=rim*quartz*direct*(.124+.68*speck);
    float flash=pow(sat(dot(reflect(-view,n),sun)),52.);
    float sparkle=pow(sat(dot(reflect(-view,n),sun)),351.)*smoothstep(.51,.81,fine.y);
    c+=key*(.022*flash+sparkle*.347)*pit;
    c+=vec3(1.,.641,.223)*(.19+.33*sound.g)*stamp*window(57.46,57.91,61.61,62.643,t);
    return c;
}

vec3 crest(vec2 point,vec4 field,float thickness,vec3 c) {
    vec2 foamCoord=point-vec2(.012,.15)*t;
    float bubbles=fbm(foamCoord*24.)+.171*fbm(foamCoord*162.);
    float lip=glow(thickness/.082);
    float release=invstep(.092,.616,thickness);
    float foam=.51*lip+.181*release+.142*field.w;
    float lace=smoothstep(.791,1.052,bubbles+foam);
    float holes=fbm(foamCoord*137.);
    float density=sat(lace*(.19+.838*holes)+lip*.33);
    vec3 light=skylight*.94+direct*(.249+.149*holes);
    return mix(c,light,density*.877);
}

vec3 seaColor(vec3 dir, vec3 p, float footprint, vec2 coords) {
    vec2 xz=p.xz;
    float lod=clamp(log2(footprint*33.),0.,4.8);
    vec4 w=waveField(xz,lod);
    bool beach=seaState.x>.5;
    vec4 shore=tide(xz);
    float distanceToWater=shore.x-xz.y;
    float rough=fbm(vec2(xz.x*14.+t*.29,xz.y*24.-t*.86));
    float line=distanceToWater+.092*(rough-.5)+.039*w.w;
    float cleared=smoothstep(-.021,.067,shore.y-xz.y+.073*(rough-.5));
    float film=smoothstep(-.049,.072,shore.z-xz.y);
    float cover=smoothstep(-.007,.037,line);
    float depth=smoothstep(.008,1.587,distanceToWater);
    float surf=seaState.z*depth;
    float visible=visibility(p,vec3(.0,1.,.0));
    vec3 normal=normalize(vec3(-w.y*surf,1.,-w.z*surf));
    float facing=max(.0,dot(normal,-dir));
    float fresnel=.039+.961*pow(1.-facing,4.91);
    vec3 reflected=reflect(dir,normal);
    reflected.y=abs(reflected.y);
    vec3 sky=horizon(reflected,1.27+lod,false);
    float shine=pow(sat(dot(reflected,sun)),838.);
    float flake=pow(sat(dot(reflected,sun)),5657.);
    float glimmer=pow(sat(dot(reflected,sun)),72.);
    sky+=direct*visible*(.14*glimmer+1.381*shine+7.41*flake);
    vec3 deep=mix(vec3(.003,.017,.045),vec3(.016,.153,.22),.426+.347*sat(1.7*w.w));
    vec3 seaLight=skylight*deep*(1.26+.87*w.y);
    seaLight+=vec3(.006,.083,.079)*pow(sat(dot(dir,sun)),3.)*smoothstep(.12,1.88,w.w);
    vec3 background=seaLight;
    if(beach && depth<1.)
        background=mix(sand(xz,-dir,.46+.52*film,cleared,visible,footprint),seaLight,depth);
    vec3 result=mix(background,sky,sat(fresnel*(.721+.143*cover)+.083*cover));
    if(beach && depth<1.) {
        float coat=(.7*film+.221*cleared)*(.27+.73*fresnel);
        result=mix(background,sky,mix(coat*.682,fresnel+.081,cover));
        if(cover>.0) result=mix(result,crest(xz,w,line,result),cover*invstep(.47,1.24,line));
    } else {
        float cap=smoothstep(1.97,3.45,w.w+.492*rough)*smoothstep(.318,.738,seaState.z);
        result+=cap*(skylight*.47+.052*direct);
    }
    vec4 mirror=textureLod(reflection,coords,1.+3.31*surf);
    float varnish=(beach?.036+.743*film:.694)*(.816-.465*surf);
    result=result*(1.-mirror.a*varnish)+mirror.rgb*varnish;
    float range=length(xz-eye.xz);
    float fade=1.-exp(-max(.0,range-4.)*(beach?.011:.0032));
    vec3 horizonLight=horizon(normalize(vec3(dir.x,.0,dir.z)),1.47,false);
    return mix(result,horizonLight*mix(.723,.946,smoothstep(124.,831.,range)),fade);
}
