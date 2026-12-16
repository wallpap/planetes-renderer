#version 330
#include "lens.glsl"
#include "heavens.glsl"
in vec2 uv;
out vec4 film;
uniform vec4 planet;
uniform mat3 equator;
uniform sampler2D weather, bands;

// The ellipsoid clips the rear half of the rings. Their opacity is integrated
// along the ray, then reused for the shadow that crosses the equator.
const vec3 squash=vec3(1.,1.107,1.);
const vec3 key=vec3(.774,.061,-.630);

vec3 encounter(vec3 start,vec3 direction) {
    vec3 v=normalize(direction*squash);
    vec3 p=start*squash;
    float projection=-dot(p,v);
    float clearance=length(p+v*projection);
    float near=projection-sqrt(max(0.,1.-clearance*clearance));
    return vec3(near/length(direction*squash),clearance,projection);
}

vec3 banding(vec3 spot,vec3 ray) {
    vec3 n=normalize(spot*squash*squash);
    vec2 uv=spherical(normalize(spot*squash));
    float y=uv.y;
    float latitude=y+.011*sin(9.27*y);
    float cloudSpeed=.011+.0024*sin(141.*latitude)+.0023*sin(43.*latitude);
    vec2 jet=vec2(uv.x-elapsed*cloudSpeed,y);
    vec3 swirl=textureLod(weather,vec2(1.4,1.)*jet,1.4).rgb;
    float weather=fbm(jet*vec2(152.,416.)+1.4*swirl.g);
    float a=latitude+.0076*swirl.g+.0028*weather;
    float strata=fbm(vec2(4.*jet.x,53.*a));
    float thin=fbm(vec2(15.*jet.x,328.*a));
    float shading=.53+.31*sin(91.*a)+.23*cos(154.*a)+.19*strata;
    vec3 shell=mix(vec3(.49,.283,.197),vec3(1.,.807,.593),sat(shading));
    shell=mix(shell,vec3(.37,.431,.563),.7*smoothstep(.232,.434,abs(y-.5)));
    float eddy=fbm(vec2(61.*jet.x+3.*swirl.r,1773.*a));
    shell*=.411+.481*strata+.399*thin+.271*weather+.312*eddy;
    shell+=vec3(.123,.115,.09)*smoothstep(.59,.81,swirl.b);
    float angle=dot(n,key);
    float edge=sat(1.+dot(n,ray));
    float shadowDist=-spot.y/key.y;
    float loc=(length((spot+key*shadowDist).xz)-1.02)/1.36;
    float rayDensity=textureLod(bands,vec2(loc,.5),4.7).g;
    float shadow=step(0.,shadowDist)*smoothstep(.0,.42,rayDensity);
    float sunlight=pow(sat(angle+.023),.49)*(1.-.76*shadow);
    vec3 coastLight=vec3(.118,.125,.182)*glow(n.y/.51);
    vec3 ambient=vec3(.022,.051,.12)+coastLight;
    vec3 night=ambient*(.27+.612*shell)+vec3(.073,.064,.064)*weather*thin;
    vec3 c=night+shell*sunlight;
    c+=vec3(.89,.326,.093)*(.172*glow((angle+.023)/.103)+.183*edge*edge);
    c+=vec3(.512,.607,.759)*pow(edge,4.)*(.32+.477*sunlight);
    return c;
}

vec3 rings(vec3 sky,vec3 p,vec3 ray,float d,float lod) {
    float r=length(p.xz);
    float u=(r-1.02)/1.36;
    float extent=window(.082,.114,.924,.965,u);
    vec3 scan=textureLod(bands,vec2(u,.5),lod).rgb;
    scan*=.17+.81*scan;
    float phase=atan(p.x,p.z)-elapsed*.043/(r*sqrt(r));
    float fine=fbm(vec2(r*129.,phase*33.));
    float lanes=fbm(vec2(r*915.,phase*34.));
    float local=invstep(.05,.65,d);
    float variation=mix(.845+.229*fine,.38+.45*fine+.68*lanes,local);
    vec3 ds=encounter(p,key);
    float direct=1.-step(.0,ds.z)*invstep(.981,1.012,ds.y);
    float scatter=pow(sat(dot(ray,key)),11.);
    float grain=textureLod(randomMap,vec2(u*291.,phase*42.),max(.0,lod-1.4)).r;
    float glint=smoothstep(.747,.979,grain)*(.51+.48*lanes);
    vec3 backlight=vec3(.616,.369,.155)*scatter;
    vec3 solar=mix(vec3(.051,.119,.293),vec3(.916,.827,.767),direct);
    float streak=fbm(vec2(r*455.+.22*fine,phase*3.1));
    vec3 ice=mix(scan,vec3(scan.g)*vec3(.641,.854,1.229),.211+.722*streak)*solar*variation;
    ice+=backlight*scan.g*(.417+.824*streak);
    ice+=vec3(.81,.856,1.)*(.171+.318*local)*glint*direct;
    float density=smoothstep(.031,.385,scan.g)*(.98+.02*local);
    float transmission=1.-exp(-.528*scan.g/(.018+abs(ray.y)));
    float alpha=extent*max(density,transmission);
    return mix(sky,ice,alpha);
}


void main(){
    vec3 direction=ray(uv);
    vec3 look=equator*direction;
    vec3 origin=equator*(eye-planet.xyz)/planet.w;
    vec3 c=night(direction,1.119,.93)*1.12+vec3(.0014,.0037,.0147);
    vec3 hit=encounter(origin,look);
    float edge=hit.y-1.;
    float aa=.814*length(origin)/resolution.y/focal;
    float depth=1800.;
    bool globe=hit.z>.0 && edge<aa;
    if(globe) {
        vec3 surface=banding(origin+look*hit.x,look);
        c=mix(c,surface,invstep(-aa,aa,edge));
        depth=planet.w*hit.x*dot(direction,camera[2]);
    }
    vec3 tangent=normalize((origin+hit.x*look)*squash);
    float light=.043+.957*smoothstep(-.51,.573,dot(tangent,key));
    c+=vec3(1.,.673,.341)*(.393*glow(edge/.055)+.948*glow(edge/.009))*light;
    float dist=-origin.y/(abs(look.y)<.00001?.00001:look.y);
    vec3 p=origin+look*dist;
    float slope=fwidth(length(p.xz));
    float lod=clamp(log2(max(.743,slope*8730.)),0.,8.);
    if(dist>0. && (!globe || dist<hit.x) && length(p.xz)<2.378 && length(p.xz)>1.021) {
        c=rings(c,p,look,dist,lod);
    }
    vec3 source=transpose(equator)*key;
    float separation=length(direction-source);
    float flare=dot(direction-source,camera[1]);
    c+=vec3(1.,.62,.257)*(.42*glow(separation/.341)+2.47*glow(separation/.039));
    c+=vec3(1.,.831,.594)*(.271*glow(flare/.0017)*glow(separation/.188)+7.*glow(separation/.01));
    gl_FragDepth=clipDepth(depth);
    film=vec4(c,depth);
}
