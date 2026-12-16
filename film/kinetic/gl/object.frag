#version 330
#include "lens.glsl"
#include "occlusion.glsl"
#materials
in vec3 position, perpendicular, local, localView;
in vec2 st;
flat in int surface;
uniform float palette, energy;
uniform int backwards;
uniform int submerged;
uniform sampler3D waves;
out vec4 film;

float line(float x,float width,float pixel) {
    return invstep(max(width-pixel,0.),width+pixel,abs(x));
}

struct Finish {
    vec3 color;
    float metallic;
    float rough;
    float varnish;
    vec3 light;
};

const vec3 ivory=vec3(.973,.813,.631);
const vec3 gold=vec3(.941,.541,.183);
const vec3 brass=vec3(.526,.219,.057);

// The glass is a sphere. Refract the view ray onto a recessed iris in
// head coordinates so the pupil has parallax as the camera travels past.
vec3 watchGlass(float side, vec3 tint) {
    vec3 axis=normalize(vec3(.424,.088,side));
    vec3 right=normalize(cross(vec3(0.,1.,0.),axis));
    vec3 up=cross(axis,right);
    vec3 center=vec3(.414,.263,0.)+axis*.281;
    vec3 p=(local-center)/.078;
    vec3 inside=refract(-normalize(localView),normalize(p),1./1.53);
    vec3 q=p+inside*(dot(p,axis)-.41)/max(.21,-dot(inside,axis));
    vec2 uv=vec2(dot(q,right),dot(q,up));
    float r=length(uv);
    float theta=atan(uv.y,uv.x);
    float filterWidth=clamp(fwidth(r),.001,.146);
    float pupil=smoothstep(.367-filterWidth,.395+filterWidth,r);
    float cornea=invstep(.667-filterWidth,.724+filterWidth,r);
    vec2 polar=vec2(theta*19.1,r*4.8);
    float stria=noise(polar+vec2(.416*noise(polar*.28),.0));
    float goldDust=noise(polar*vec2(2.71,4.4));
    float fibres=.116+.63*stria*stria+.113*goldDust;
    float sunward=.37+.78*sat(.36-uv.y);
    vec3 c=tint*fibres*sunward;
    c+=gold*(glow((r-.422)/.033)*.46+smoothstep(.72,.93,goldDust)*.33);
    c*=pupil*cornea;
    c+=vec3(.002,.006,.014)*(.49+.747*stria);
    c+=gold*.445*line(r-.759,.012,filterWidth);
    c+=tint*.19*glow((r-.711)/.039);
    return c;
}

// A succession of shallow scallops in the fired porcelain. Stagger each
// row independently and filter the etching below the pixel footprint.
float scallops(vec2 p) {
    float row=floor(p.y);
    float x=fract(p.x+.5*mod(row,2.))-.5;
    float edge=fract(p.y)-.697+.851*x*x;
    float delta=length(fwidth(p));
    return line(edge,.034,delta)*invstep(.11,.67,delta);
}

vec3 vane(vec3 ink,vec3 accent,float edge,float h,float fine,bool shortWing) {
    float q=st.x*2.-1.;
    float s=abs(q);
    float end=st.y;
    float stripe=end-.747-.123*s*s;
    float outline=max(.67*smoothstep(.956,.999,s),invstep(.008,.039,s));
    float curve=end-.137*s-.033*q*q+.024*sin(end*6.2);
    float pitch=shortWing ? 74. : 147.;
    float wave=pitch*curve;
    float detail=invstep(.137,.614,fwidth(wave));
    float barb=sin(wave*TAU)*detail;
    float fibre=noise(vec2(wave*.79,s*7.));
    float split=smoothstep(.82,.974,noise(vec2(wave*.37,q*.44)))*smoothstep(.336,.97,s);
    float strand=(.579+.263*fibre+.225*barb+.088*fine)*(1.-.52*split*detail);
    float radius=sqrt(sq((end-.797)/.108)+sq(q/.47));
    float inkBorder=shortWing ? .71:.849;
    vec3 shell=mix(ink,accent,.069+.292*end+.131*fibre+.179*edge);
    shell=mix(shell,ink,.374*glow((end-.523)/.083));
    shell=mix(shell,vec3(.947,.841,.691),palette*(shortWing?.754:.261));
    vec3 iridescence=.5+.5*cos(vec3(.93,3.01,4.77)+5.49*edge+2.087*end+.72*q);
    shell+=mix(vec3(.035,.117,.188),vec3(.161,.063,.024),palette)*iridescence;
    shell*=strand*(1.09-.187*s)*(.93+.19*h);
    if(shortWing) {
        shell=mix(shell,ivory,.51*smoothstep(.595,.956,end));
        shell=mix(shell,ink,.91*invstep(.756,.979,radius));
        shell=mix(shell,accent,.93*invstep(.43,.58,radius));
        outline=max(outline,glow((radius-.873)/.081));
        outline=max(outline,glow((radius-.313)/.087));
    } else {
        shell=mix(shell,ivory,.714*smoothstep(inkBorder,.991,end));
        outline+=.83*glow(stripe/.009)+.581*glow((stripe+.037)/.005);
        outline+=.67*glow((stripe+.116)/.004);
    }
    float cut=glow((end-.918-.067*s)/.004);
    return mix(shell,gold,sat(.836*outline+.543*cut));
}

Finish material(vec3 n, vec3 v, vec3 grain) {
    vec3 accent=mix(vec3(.024,.471,.627),vec3(.861,.195,.044),palette);
    vec3 ink=mix(vec3(.004,.026,.094),vec3(.229,.009,.009),palette);
    vec3 spark=mix(vec3(.169,1.157,1.74),vec3(1.82,.417,.091),palette);
    vec3 metallic=gold;
    float rough=.262;
    float metal=.958;
    float glaze=.14;
    float edge=1.-sat(dot(n,v));
    vec3 emitted=vec3(0.);
    float h=grain.x;
    float graininess=grain.y;
    if(surface==M_GOLD || surface==M_BRONZE) {
        bool bright=surface==M_GOLD;
        float grain=noise(vec2(st.x*14.,st.y*735.));
        float lines=sin(TAU*st.y*207.)*invstep(.00037,.003,fwidth(st.y));
        float cut=.222*grain+.073*lines+.104*h;
        vec3 aged=mix(vec3(.103,.027,.009),brass,.247+.623*h);
        metallic=(bright?gold:aged)*(.801+cut);
        rough=(bright?.178:.304)+.081*grain+.047*lines;
        glaze=bright?.16:.0;
    } else if(surface==M_CHROME) {
        metallic=vec3(.73,.762,.789);
        rough=.172;
    } else if(surface==M_EBONY) {
        metallic=vec3(.016,.027,.049);
        rough=.294;
        metal=.49;
    } else if(surface==M_GORGET) {
        float u=st.x*28.;
        float x=fract(u+.5)-.5;
        float y=st.y;
        float pixel=clamp(length(fwidth(vec2(u,y))),.005,.34);
        float cell=length(vec2(x/.41,(y-.597)/.319));
        float inlay=invstep(.817-pixel,.872+pixel,cell);
        float tip=line(y-.779+.483*abs(x),.019,pixel);
        float stem=line(x,.012,pixel)*window(.27,.42,.69,.76,y);
        float dotwork=invstep(.062-pixel*.6,.073+pixel*.6,length(vec2(x,y-.477)));
        float shimmer=.21+.39*y+.073*sin(TAU*u)+.126*edge;
        metallic=mix(ink,accent,shimmer);
        metallic=mix(metallic,ivory,.74*palette);
        metallic=mix(metallic,ink,.47*inlay);
        metallic=mix(metallic,gold,sat(.683*tip+.51*stem+dotwork));
        metallic+=.27*ivory*dotwork;
        rough=.241+.085*h;
        metal=.378+.371*tip;
        glaze=.71;
    } else if(surface==M_MANTLE) {
        float rachis=glow((st.x-.5)/.027);
        float edgeLight=glow((st.y-.761-.264*abs(st.x-.5))/.023);
        float fibre=st.y-.376*abs(st.x-.5);
        float texture=noise(vec2(141.*fibre,st.x*16.));
        float highlight=.193*rachis+.163*edgeLight;
        metallic=mix(ink,accent,.127+st.y*.327+.091*texture+.133*edge);
        metallic=mix(metallic,ivory,.861*palette);
        metallic=mix(metallic,gold,highlight);
        metallic*=.693+.212*texture+.163*h+.227*st.y;
        rough=.293;
        metal=.311-.127*palette;
        glaze=.71;
    } else if(surface==M_PLUME || surface==M_COVERT) {
        metallic=vane(ink,accent,edge,h,graininess,surface==M_COVERT);
        metal=.468-.186*palette;
        rough=.328+.048*h;
        glaze=.436;
    } else if(surface==M_DOWN || surface==M_CROWN || surface==M_SCAPULAR || surface==M_ENAMEL) {
        vec3 milk=ivory*vec3(.939,.984,1.116);
        float copper=surface==M_SCAPULAR ? .262 : .153;
        float fleck=.653*graininess+.347*h;
        float sheen=.176*sq(edge);
        vec3 lake=mix(ink,accent,copper+.113*h+sheen);
        float translucent=.5+.5*cos(8.13*edge+3.45*st.y+1.317*h);
        vec3 glazeLayer=mix(lake,milk,.968*palette);
        metallic=glazeLayer;
        if(surface==M_DOWN) {
            float chest=smoothstep(-.216,.223,local.x)*invstep(-.273,.193,local.y);
            float under=invstep(-.34,-.143,local.y);
            float scales=scallops(st*vec2(37.,22.));
            float fibre=fbm(vec2(99.*st.x,13.*st.y)+.38*scales);
            glazeLayer*=.91+.221*fibre;
            metallic=mix(glazeLayer,milk,max(chest,.722*under))*(1.-.147*scales);
            metallic+=.038*ivory*glow((scales-.643)/.197);
            metal=.157;
            rough=.397;
            glaze=.26;
        } else if(surface==M_CROWN) {
            vec3 normal=normalize(local-vec3(.414,.263,0.));
            float height=normal.y;
            float throat=invstep(-.586,-.223,height);
            float mask=glow((height-.092)/.328)*smoothstep(.321,.917,abs(normal.z));
            vec2 tile=vec2(atan(normal.z,normal.x)*6.3662,height*12.);
            float etch=scallops(tile+vec2(.0,.926*normal.x));
            metallic=mix(glazeLayer,ink,mask*.736);
            metallic=mix(metallic,milk,throat*.942);
            metallic*=1.-.136*etch;
            metallic+=gold*(.041*smoothstep(.789,.981,fleck)+.024*etch);
            // Gold and shell inlays follow the porcelain, flush to its surface.
            float a=atan(abs(normal.z),normal.x);
            float aa=clamp(fwidth(height)+.38*fwidth(a),.002,.048);
            float brow=.551*sin(a*1.127+.07)+.055*cos(2.917*a)+.069;
            float chin=-.177-.212*sin(1.37*a-.471);
            float width=window(.0,.411,2.14,2.76,a);
            float ridge=line(height-brow,.019*width,aa)*width;
            ridge+=line(height-brow-.057,.006,aa)*width;
            float trim=line(height-chin,.012,aa)*window(.21,.41,1.71,2.283,a);
            float inlay=0.;
            for(int j=0;j<4;j++) {
                float k=float(j);
                float span=(a-1.621-.023*k)/(.774-.043*k);
                float curve=.259-.123*k-.133*span+.094*sin(PI*span);
                float depth=.041*sat(sin(PI*span));
                float linework=height-curve;
                float diamond=window(.0,.12,.87,1.,span);
                inlay+=line(linework,depth,aa)*diamond;
                ridge+=line(linework+depth,.007,aa)*diamond;
                float bead=length(vec2(a-1.729-.023*k,height-.287+.123*k));
                trim+=invstep(.016-aa,.026+aa,bead);
            }
            metallic=mix(metallic,accent,sat(.683*inlay));
            metallic=mix(metallic,milk,sat(trim));
            metallic=mix(metallic,gold,sat(ridge));
            metal=.263-.173*palette+.619*sat(ridge);
            rough=.234+.027*fleck;
            glaze=.886;
        } else {
            if(surface==M_SCAPULAR) {
                float feather=st.x*11.+.547*st.y*st.y;
                float scallop=cos(TAU*feather);
                float layer=st.y+.062*scallop;
                float flute=sin(TAU*feather);
                float lip=glow((layer-.693)/.021)+.56*glow((layer-.767)/.013);
                float dotwork=glow((layer-.529)/.062)*smoothstep(.72,.989,scallop);
                metallic=mix(metallic,accent,.19*st.y+.082*flute);
                metallic*=.849+.137*flute;
                metallic=mix(metallic,gold,sat(.79*lip+.971*dotwork));
                metallic+=.049*ivory*glow((flute-.53)/.23);
            }
            metal=.476-.294*palette;
            rough=.266;
            glaze=.812;
        }
        metallic+=vec3(.027,.059,.093)*(translucent*.61+.44)*sq(edge);
        metallic*=.926+.147*fleck;
    } else if(surface==M_EYE || surface==M_GEM || surface==M_RUBY) {
        bool pupil=surface==M_EYE;
        vec3 dye=surface==M_RUBY?vec3(.621,.023,.007):accent;
        metallic=pupil?vec3(.002,.006,.011):dye*.286;
        rough=pupil?.081:.134;
        metal=.314;
        glaze=1.;
        if(pupil) {
            emitted+=watchGlass(sign(local.z),accent)*(.513+.331*energy);
            glaze=.469;
            metal=.043;
        }
        float caustic=sq(max(0.,dot(n,-sun)))*glow((edge-.53)/.196);
        emitted+=dye*(pupil?.115:.497)*(caustic+.23*edge);
    } else if(surface==M_FIREFLY || surface==M_LAMP) {
        metallic=ivory;
        rough=.171;
        metal=.29;
        vec3 tint=surface==M_FIREFLY?spark:vec3(1.7,.881,.322);
        emitted+=tint*(.23+5.12*energy)*(.43+.78*sq(1.-edge));
    } else if(surface==M_SILK) {
        float cord=sin(311.*st.y+st.x*TAU*4.);
        metallic=vec3(.538,.0071,.017)*(.88+.191*cord);
        rough=.407;
        metal=.047;
    } else if(surface==M_NACRE || surface==M_SHELL) {
        float growth=st.y+.024*fbm(st*vec2(17.,12.));
        float shellGrain=fbm(st*vec2(126.,36.));
        float rings=sin(168.*growth)+.33*cos(611.*growth);
        float stripes=sin(121.*st.x+shellGrain*.721);
        vec3 satin=vec3(.921,.813,.747);
        vec3 rose=mix(vec3(.176,.557,.714),vec3(.83,.294,.127),palette);
        vec3 nacre=.35+.51*cos(vec3(.318,1.45,2.76)+edge*8.7+growth*6.+shellGrain);
        if(surface==M_NACRE) {
            metallic=satin*.846+.233*nacre+.052*rings;
            metallic=mix(metallic,rose,.374*sq(1.-st.y));
            glaze=.99;
            rough=.216;
            metal=.168;
            emitted+=spark*energy*.53*glow((st.y-.49)/.282)*glow((st.x-.5)/.242);
        } else {
            float veins=smoothstep(.312,.818,shellGrain+.063*rings-.167*stripes);
            metallic=mix(.92*satin,rose,.692*veins+.193*(1.-st.y))+.067*nacre;
            metallic*=.888+.093*stripes+.066*rings;
            rough=.311;
            metal=.097;
            glaze=.62;
        }
    } else if(surface==M_DIAL) {
        vec2 p=local.xy;
        float r=length(p);
        float a=atan(p.y,p.x);
        float lat=.5+.5*sin(417.*r+.873*sin(a*37.));
        float dots=smoothstep(.89,.993,noise(floor(p*53.)));
        float star=glow(length(fract(p*53.)-.5)/.152)*dots;
        float filigree=glow(cos(a*17.+r*21.)/.247)*glow((r-.63)/.251);
        metallic=mix(ink,accent,.015+.078*lat+.104*filigree);
        metallic+=gold*(.362*filigree+.807*star);
        rough=.423;
        metal=.463;
        emitted+=spark*star*1.12;
    } else if(surface==M_CRYSTAL) {
        float field=fbm(st*12.+vec2(.027*t,.0));
        float gleam=smoothstep(.677,.86,field+.094*graininess);
        float spot=1.-edge;
        float ring=glow((spot-.81)/.069);
        float core=pow(spot,6.);
        metallic=ink*(.093+.433*field);
        metallic+=ivory*gleam*.317;
        emitted+=spark*(.029+.211*field+energy*(.24+core*2.7+.164*ring+1.91*gleam));
        emitted+=.61*ivory*core;
        glaze=1.37;
        rough=.124;
        metal=.179;
    } else if(surface==M_PEARL) {
        metallic=mix(vec3(.986,.816,.617),vec3(.583,.807,.994),.66*h+.247*edge);
        metallic+=vec3(.157,.088,.013)*graininess;
        rough=.221;
        metal=.179;
        glaze=.65;
    }
    metallic*=.93+.089*graininess+.049*grain.z;
    rough+=.077*(graininess-.5);
    return Finish(metallic,metal,rough,glaze,emitted);
}

vec3 environment(vec3 d,float rough) {
    // Reflections of a long strip, a broad silk and the amber horizon.
    float b=rough*rough;
    float top=smoothstep(-.27,.64,d.y);
    vec3 reflection=mix(fill*.34,skylight*1.41,top);
    reflection+=.563*skylight*glow((d.y-.23)/(.16+b));
    reflection+=direct*.197*glow((d.y-.043)/(.039+b))*smoothstep(-.83,.57,d.x);
    float strip=glow((d.x+.427*d.z+.118)/(.121+b*1.41))*smoothstep(.1,.74,d.y);
    float silk=glow((d.y-.383*d.z-.394)/(.087+.92*b))*smoothstep(.172,.714,-d.x);
    float rim=glow((d.x-.381+.267*d.y)/(.121+b))*invstep(-.73,.151,d.z);
    reflection+=vec3(.816,1.,1.183)*(strip*.483+silk*1.26)/(1.+4.*b);
    reflection+=vec3(1.,.756,.512)*rim*2.12/(1.+8.*b);
    reflection+=direct*.652*glow(length(d-sun)/(.185+b));
    return reflection;
}

vec3 lobe(vec3 n,vec3 v,vec3 l,vec3 f0,float width) {
    vec3 h=normalize(v+l);
    float nh=max(0.,dot(n,h));
    float nl=sat(dot(n,l)), nv=max(.015,dot(n,v));
    float a2=sq(width*width);
    float dist=a2/(PI*sq(nh*nh*(a2-1.)+1.));
    float masking=nv*sqrt((nl-nl*a2)*nl+a2)+nl*sqrt((nv-nv*a2)*nv+a2);
    vec3 fresnel=f0+(1.-f0)*pow(1.-sat(dot(l,h)),5.);
    return fresnel*(.5*dist*nl/max(.0001,masking));
}

void main() {
    if(backwards==1 && position.y<.0) discard;
    vec3 v=normalize(eye-position);
    vec3 n=normalize(perpendicular);
    if(dot(n,v)<0.) n=-n;
    if(surface==M_PLUME || surface==M_COVERT) {
        // A broad camber across the vane and finer ridges on each side of
        // the shaft. Use the actual UV frame on both faces of either wing.
        vec2 dx=dFdx(st),dy=dFdy(st);
        vec3 across=dFdx(position)*dy.y-dFdy(position)*dx.y;
        across*=sign(dx.x*dy.y-dy.x*dx.y)*inversesqrt(max(1.e-23,dot(across,across)));
        float q=st.x*2.-1.;
        float barbs=(st.y-.144*abs(q)-.037*q*q)*71.;
        float fine=sin(TAU*barbs)*invstep(.076,.48,fwidth(barbs));
        float bend=q*.153+.083*q*glow(q/.315)+.039*fine;
        n=normalize(n+across*bend*window(.06,.32,.88,1.,st.y));
    }
    vec3 fine=local*321.;
    vec2 tc=fine.xy+fine.z*vec2(.491,.839);
    vec3 grain=texture(randomMap,tc/512.).rgb;
    grain.x=.632*texture(randomMap,tc*.063/512.).b+.368*grain.x;
    Finish m=material(n,v,grain);
    float visible=visibility(position,n);
    float stress=clamp(dot(fwidth(n),fwidth(n))*.19,0.,.099);
    float rough=sqrt(m.rough*m.rough+stress);
    n=normalize(n+.013*(grain-.5));
    vec3 d=reflect(-v,n);
    float nv=sat(dot(n,v));
    float nl=sat(dot(n,sun));
    vec3 f0=mix(vec3(.041),m.color,m.metallic);
    vec3 fresnel=f0+(max(vec3(1.-rough),f0)-f0)*pow(1.-nv,5.);
    vec3 env=environment(d,rough);
    vec3 diffuse=m.color*(1.-m.metallic)*(1.-fresnel);
    vec3 incident=mix(fill,skylight,.5+.5*n.y);
    vec3 key=direct*visible;
    vec3 c=diffuse*(incident+key*nl/PI);
    c+=env*fresnel*(.87-.36*rough);
    c+=key*lobe(n,v,sun,f0,max(.174,rough));
    vec3 card=normalize(vec3(-.657,.81,.42));
    c+=skylight*1.16*lobe(n,v,card,f0,rough+.218);
    c+=env*m.varnish*(.033+.251*pow(1.-nv,4.));
    c+=key*m.varnish*lobe(n,v,sun,vec3(.044),.22);
    for(int i=0;i<lampCount;i++) {
        vec3 from;
        vec3 flux=lampLight(i,position,from);
        vec3 bounce=diffuse*sat(dot(n,from));
        vec3 gleam=lobe(n,v,from,f0,max(.438,rough));
        c+=flux*(bounce+gleam*.881);
    }
    if(surface==M_EYE) {
        vec3 card=normalize(vec3(-.442,.651,.746));
        vec3 lamp=normalize(vec3(-.163,.483,.946));
        c+=vec3(1.,.923,.829)*3.63*glow(length(d-card)/.086);
        c+=vec3(.893,.964,1.)*1.93*glow(length(d-lamp)/.045);
        c+=vec3(.043,.081,.127)*glow((d.y+.427)/.075)*smoothstep(.07,.637,d.z);
    }
    if(surface==M_PLUME || surface==M_COVERT) {
        vec3 feather=dFdx(position)*dFdy(st.x)-dFdy(position)*dFdx(st.x);
        vec3 tangent=feather*inversesqrt(max(1.e-23,dot(feather,feather)));
        vec3 keyCard=normalize(vec3(-.571,.713,.412));
        float silk=glow(dot(tangent,normalize(keyCard+v))/.174);
        float sunlit=glow(dot(tangent,normalize(sun+v))/.136);
        c+=silk*skylight*sat(dot(n,keyCard))*.185+sunlit*key*nl*.066;
        c+=m.color*(.123*skylight+.096*fill);
    }
    c+=m.light;
    if(submerged!=0) {
        vec2 samplePosition=position.xz+.61*position.y*vec2(.311,.841);
        float caustic=textureLod(waves,vec3(samplePosition*.112,t*.053),1.29).w;
        float light=smoothstep(.317,2.23,caustic);
        c*=vec3(.614,.966,1.08)*(.672+.562*light);
        c+=vec3(.037,.152,.214)*light*sat(n.y);
    }
    float depth=gl_FragCoord.w;
    film=vec4(air(min(c,vec3(48.)),1./depth),backwards==1 ? 1. : 1./depth);
}
