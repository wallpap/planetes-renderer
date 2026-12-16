#version 330
#include "lens.glsl"
#include "dome.glsl"
in vec2 uv;
out vec4 film;
uniform vec4 shelf; // wind offset, base, depth, coverage
uniform sampler3D waves;

// All positions below are expressed in cloud-layer depths. Light and
// camera rays traverse the same fixed field, including through a gap.
float cloudWater(vec3 p,float lod) {
    if(p.y<.0 || p.y>1.21) return .0;
    vec3 q=p*vec3(.093,.113,.079)+vec3(shelf.x,.427,.614);
    vec3 a=textureLod(billows,q,lod).rgb;
    float bottom=1.-smoothstep(.0,.186,p.y);
    float top=smoothstep(.32,1.21,p.y);
    float edge=.298*bottom+.372*top;
    float humidity=.417*a.x+.49*a.z+shelf.w-.859-edge;
    if(humidity<-.156) return .0;
    vec3 detail=textureLod(billows,q*2.71+.341,lod+.117).rgb;
    float contour=.168*(detail.r-.5)+.129*(detail.b-.5)+.057*(a.g-.5);
    humidity+=contour;
    if(humidity<-.077) return .0;
    vec2 ice=textureLod(billows,q*8.73-.166,lod+.37).rg;
    humidity+=.078*(ice.r-.5)+.039*(ice.g-.5);
    return smoothstep(-.046,.119,humidity)*window(.0,.141,.931,1.21,p.y);
}

float lightPath(vec3 p,float lod) {
    // Approximate the optical depth to the key in successively wider steps.
    float mass=.024*cloudWater(p+sun*.014,lod);
    mass+=.049*cloudWater(p+sun*.052,lod+.2);
    mass+=.107*cloudWater(p+sun*.123,lod+.42);
    mass+=.193*cloudWater(p+sun*.274,lod+.77);
    mass+=.374*cloudWater(p+sun*.569,lod+1.13);
    mass+=.746*cloudWater(p+sun*1.119,lod+1.56);
    return mass;
}

vec3 openAir(vec3 d) {
    if(d.y>=.0) return horizon(d,.0,true);
    float range=(.84*shelf.z+eye.y)/max(.0001,-d.y);
    vec2 sea=eye.xz+d.xz*range;
    float lod=clamp(log2(.054*range),.0,4.);
    vec3 wave=textureLod(waves,vec3(sea*.061,t/13.4),lod).xyz;
    vec3 normal=normalize(vec3(-.379*wave.y,1.,-.379*wave.z));
    vec3 glass=reflect(d,normal);
    glass.y=abs(glass.y);
    float spec=pow(sat(dot(glass,sun)),263.);
    vec3 water=vec3(.009,.077,.139)+skylight*(.041+.023*wave.x);
    vec3 light=horizon(glass,2.27+lod,false)+direct*spec*.719;
    float fresnel=.041+.91*pow(1.-sat(dot(normal,-d)),4.7);
    vec3 distant=horizon(normalize(vec3(d.x,.0,d.z)),5.97,false);
    return mix(mix(water,light,fresnel),distant,1.-exp(-range*.013));
}

void main() {
    vec3 d=ray(uv);
    vec3 ground=openAir(d);
    vec3 origin=(eye-vec3(.0,shelf.y,.0))/shelf.z;
    float alignment=sat(dot(d,sun));
    float halo=pow(alignment,12.);
    float forward=.313+.331*halo+1.324*pow(alignment,54.);
    vec3 radiance=vec3(.0);
    float trans=1.;
    float jitter=hash(gl_FragCoord.xy);
    for(int i=0;i<112;i++) {
        float k=float(i)+jitter;
        float range=k*(.0096+k*.000568);
        float ds=.0096+k*.001136;
        vec3 pos=origin+d*range;
        if((pos.y<.0 && d.y<.0)||(pos.y>1.21 && d.y>.0)) break;
        float lod=max(.0,log2(.31+ds*11.));
        float mass=cloudWater(pos,lod);
        if(mass<.001) continue;
        float attenuation=1.-exp(-19.61*mass*ds);
        float optical=lightPath(pos,lod);
        float directSun=exp(-10.71*optical);
        float scatter=exp(-2.26*optical);
        float upper=smoothstep(.09,.961,pos.y);
        vec3 sky=scatter*vec3(.062,.083,.123)+skylight*(.241+.638*upper);
        vec3 key=direct*(directSun*forward+.126*scatter+.026*upper);
        vec3 powder=(key+sky)*(.737+.317*mass);
        float haze=1.-exp(-.071*range);
        radiance+=mix(powder,ground*.43+skylight*.47,haze)*trans*attenuation;
        trans*=1.-attenuation;
        if(trans<.006) break;
    }
    vec3 c=radiance+ground*trans;
    c+=solar*halo*(.016+.084*sqrt(trans));
    film=vec4(c,1800.);
}
