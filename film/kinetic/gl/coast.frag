#version 330
#include "lens.glsl"
#include "occlusion.glsl"
#include "dome.glsl"
#include "tideline.glsl"

in vec2 uv;
out vec4 film;

void main() {
    vec3 d=ray(uv);
    float z=1800.;
    vec3 c;
    if(d.y<-.00017) {
        float range=-eye.y/d.y;
        vec3 p=eye+range*d;
        float pixel=range/(resolution.y*focal);
        if(seaState.x<.5 && d.y<-.027) {
            float roll=smoothstep(.027,.196,-d.y);
            float slope=textureLod(waves,vec3(p.xz/9.83,t/13.4),.811).x;
            float height=1.31*slope*roll*seaState.z;
            range=(height-eye.y)/d.y;
            p=eye+range*d;
        }
        c=seaColor(d,p,pixel,uv);
        z=min(z,dot(p-eye,camera[2]));
    } else {
        c=horizon(d,.0,true);
    }
    gl_FragDepth=clipDepth(z);
    film=vec4(c,z);
}
