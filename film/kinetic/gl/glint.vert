#version 330
#include "lens.glsl"
in vec4 source;
in vec2 level;
out vec2 xy;
out vec4 light;
uniform sampler2D negative;
uniform float weight,focus,iris;
void main(){
    vec4 center=projection*vec4(source.xyz,1.);
    float range=center.w;
    vec2 p=.5+.5*center.xy/max(.001,range);
    float closest=textureLod(negative,p,.0).a;
    float gate=smoothstep(-.06,.08,(closest+1.29*source.w-range)/max(.001,source.w));
    float width=clamp(.076+source.w*focal*.317/max(.001,range),.054,.529);
    float blur=abs(iris*(1.-focus/max(.017,range)));
    vec2 r=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    xy=(2.*r-1.)*vec2(1.82,1.);
    vec2 screen=p+xy*width/aspect;
    vec3 tint=mix(vec3(.189,.793,1.92),vec3(2.27,.773,.182),level.y);
    light=vec4(weight*level.x*tint*gate,blur/width);
    gl_Position=vec4(2.*screen-1.,0.,1.);
    if(range<.02) gl_Position=vec4(-3.,-3.,0.,1.);
}
