#version 330
#include "lens.glsl"
#include "seeds.glsl"

uniform mat3 attitude;
uniform vec4 spiral;
uniform float brilliance;
uniform int kind;
out vec4 emitter;

vec3 diskStars(vec4 a,vec4 b,vec4 c,out float v) {
    float r=.016+1.017*pow(a.x,.778);
    float theta=3.38*log(.081+r);
    float thickness=b.w+c.y+c.z-1.5;
    float sector=floor(4.*a.y)*.5*PI;
    float phase=theta+sector+.376*thickness+.093*sin(theta*3.+b.y*4.);
    if(b.x<.194) phase=TAU*a.y;
    float h=(b.z+a.z+c.x-1.5)*(.051+.128*exp(-11.*r));
    vec3 local=vec3(r*cos(phase),r*sin(phase),h);
    v=(.079+.127*pow(a.w,19.))*(.624+.686*r)*invstep(.849,1.04,r);
    return spiral.xyz+attitude*local*spiral.w;
}

void main(){
    uint id=uint(gl_VertexID)+uint(kind)*33271u;
    vec4 a=values(id);
    vec4 b=values(id+63112u);
    vec4 c=values(id+721u);
    vec3 p;
    float light=1.;
    float size;
    if(kind==0) {
        p=diskStars(a,b,c,light);
        float dist=max(.017,distance(p,eye)/spiral.w);
        size=clamp((1.461+4.721*pow(a.w,24.))/sqrt(dist),.97,16.4);
        light*=brilliance*smoothstep(.009,.073,dist);
        if(b.y>.948)light*=3.1;
    } else {
        // A stationary field in world space. Only real camera translations
        // produce forward parallax. An outer fade masks periodic wraparound.
        float extent=spiral.w*.791;
        vec3 relative=fract(a.xyz-eye/extent+.5)-.5;
        p=eye+relative*extent;
        float radius=length(relative);
        float distance=sat(1.-2.*radius);
        size=(1.24+2.791*b.x)*(1.+2.318*pow(distance,9.));
        light=invstep(.37,.499,radius)*smoothstep(.014,.08,radius)*(.141+.477*b.y);
    }
    float color=c.x;
    vec3 tone=mix(vec3(.286,.627,2.137),vec3(.967,1.07,1.341),smoothstep(.0,.686,color));
    tone=mix(tone,vec3(2.034,.941,.334),smoothstep(.697,.951,color));
    light*=.314+.763*pow(.5+.5*sin(7.891*b.w+t*(.517+c.x*2.114)),2.);
    vec4 clip=projection*vec4(p,1.);
    float gate=smoothstep(.016,.183,clip.w);
    float diameter=max(1.26,size*resolution.y/1080.);
    emitter=vec4(tone,light*gate);
    gl_Position=clip;
    gl_PointSize=diameter;
}
