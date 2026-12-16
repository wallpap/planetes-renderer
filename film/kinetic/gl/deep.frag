#version 330
#include "lens.glsl"
uniform sampler3D waves,billows;
uniform vec3 shaft;
in vec2 uv;
out vec4 film;

void main(){
    vec3 d=ray(uv);
    float angle=length(d-normalize(shaft));
    float height=smoothstep(-.311,.761,d.y);
    vec3 c=mix(vec3(.00033,.00159,.0081),vec3(.009,.142,.21),height);
    vec2 beyond=d.xz/max(.043,d.y)+eye.xz*.031;
    vec4 coast=textureLod(waves,vec3(beyond*.19,t*.067),.21);
    float facet=textureLod(waves,vec3(beyond*.71,-t*.091),.73).w;
    float sunpath=glow(angle/.397);
    float scatter=glow(angle/.81);
    float bright=smoothstep(.69,1.41,.88+coast.z+.33*coast.y+.12*facet);
    vec3 surface=vec3(.113,.717,.917)*(.216+.891*sunpath);
    c+=height*height*bright*surface;
    c+=vec3(.791,.967,.986)*1.62*glow(angle/.143);
    c+=vec3(.036,.221,.357)*scatter;
    // Project the paths of caustic beams through suspended dust at depth.
    float shafts=.0;
    for(int i=0;i<19;i++) {
        float z=.87+float(i)*1.19;
        vec3 p=eye+d*z;
        vec3 ray=normalize(shaft);
        vec2 wave=p.xz-p.y*ray.xz/ray.y;
        float light=textureLod(waves,vec3(wave*.021,t*.047),1.6).w;
        vec2 salt=textureLod(billows,p*.039+.0041*t,1.04).rg;
        shafts+=smoothstep(.081,1.71,light)*(.5+.527*salt.x)*exp(-.086*z);
    }
    c+=vec3(.021,.291,.394)*(.293+height)*shafts*(.016+.062*scatter);
    c*=.43+.637*sat(.55+d.y);
    film=vec4(c,73.);
}
