#version 330
#include "lettering.glsl"
uniform vec2 resolution;
out vec3 light;

vec3 random3(float seed) {
    vec3 v=fract(vec3(seed)*vec3(.14671,.10313,.09737));
    v+=dot(v,v.zxy+34.217);
    return fract((v.xxy+v.yzz)*v.yzx);
}

void main() {
    gl_Position=vec4(-3.,-3.,0.,1.);
    gl_PointSize=1.;
    light=vec3(0.);
    float id=float(gl_VertexID);
    vec3 a=random3(id+11.);
    vec3 b=random3(125.1+id);
    vec2 q=a.xy;
    vec4 ink=textureLod(captions,q,.63);
    if(ink.r<.29) return;
    float age=textTime.x;
    float left=textTime.y;
    float clock=age-penTime(q,ink.a);
    bool hand=textStyle==3;
    bool title=textStyle==2;
    float travel=hand?.41:title?1.71:.66;
    float release=letterFade()*(1.145+.62*b.z);
    float flight=clamp(1.-left/release,0.,1.);
    float alight=clamp(1.-(clock+.18)/(travel*(.673+.579*b.x)),0.,1.);
    float drift=flight-alight;
    float gate=smoothstep(.0,.149,age)*smoothstep(.0,.152,left);
    float appearance=hand?smoothstep(-.037,.044,clock):smoothstep(-.283,.078,clock);
    float glint=sin(3.141593*pow(abs(drift),.846));
    float fire=gate*appearance*glint*glint;
    if(fire<.005) return;
    vec2 delta=(q-.5)*textBox.zw;
    vec2 wind=vec2(57.+82.*b.y,-53.+77.*b.z);
    if(textStyle==1) wind=vec2(-61.+69.*b.y,-42.-82.*b.z);
    if(title) wind=vec2(114.+217.*b.y,-87.+101.*b.z);
    if(hand) wind=vec2(34.+74.*b.y,-68.+113.*b.z);
    if(textMotion.w>.5) wind=vec2(-23.+52.*b.y,-52.-121.*b.z);
    float current=6.28*a.z+3.1*age;
    delta+=wind*drift*abs(drift)+vec2(17.*sin(current),24.*cos(current))*drift;
    vec2 position=textBox.xy+angleOfType()*delta;
    gl_Position=vec4(position/page*2.-1.,0.,1.);
    float specular=pow(b.x,6.);
    float radius=(2.51+4.1*specular+1.86*a.z)*(hand?1.28:1.);
    gl_PointSize=max(1.,radius*resolution.y/1080.);
    vec3 tint=inkTone(q,ink.a);
    vec3 hue=mix(tint,vec3(1.,.45,.138),.431*b.y*(1.-textMotion.w));
    light=hue*hue*fire*(.143+2.01*specular)*(title||hand?1.:.65);
}
