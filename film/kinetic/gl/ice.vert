#version 330
#include "lens.glsl"
#include "seeds.glsl"
in vec3 unitVertex;
in vec4 body;
out vec3 local,position,normal;
flat out vec4 tint;

void main() {
    vec4 choice=values(uint(gl_InstanceID)+124u);
    vec4 axis=values(uint(gl_InstanceID)+6511u);
    vec3 dimension=vec3(1.17,.50,1.01)+vec3(.41,.43,.189)*(axis.xyz-.5);
    vec3 unit=unitVertex;
    float facet=sin(dot(unit,vec3(2.,3.1,-5.23))+6.*axis.y);
    float shoulder=sin(dot(unit,vec3(4.13,1.2,.71))+5.*axis.x);
    vec3 p=dimension*unit*(1.+.196*facet+.221*shoulder);
    local=p*.297+.5;
    p.x+=.27*p.y;
    vec3 n=unit/dimension;
    float pitch=axis.w*TAU+elapsed*(choice.y-.5)*3.18;
    float roll=axis.z*TAU+elapsed*(choice.w-.5)*2.78;
    float yaw=axis.x*TAU+elapsed*(choice.x-.5)*1.88;
    p.xy=spin(roll)*p.xy;
    p.yz=spin(pitch)*p.yz;
    p.xz=spin(yaw)*p.xz;
    n.xy=spin(roll)*n.xy;
    n.yz=spin(pitch)*n.yz;
    n.xz=spin(yaw)*n.xz;
    normal=normalize(n);
    vec3 center=body.xyz*vec3(1.,1.,-1.);
    position=p*body.w+center;
    tint=vec4(choice.xyz,body.w);
    gl_Position=projection*vec4(position,1.);
}
