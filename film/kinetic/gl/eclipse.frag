#version 330
#include "lens.glsl"
#include "heavens.glsl"
in vec2 uv;
out vec4 film;

void main(){
    vec3 d=ray(uv);
    vec3 star=vec3(.0,.0,-1.);
    vec3 satellite=normalize(vec3(.073-.123*progress,-.032+.041*progress,-1.));
    float r=.163;
    float radius=length(cross(star,d));
    float impact=length(cross(satellite,d));
    float aa=.92/(focal*resolution.y);
    float edge=r+.002;
    float cover=invstep(edge-aa,edge+aa,impact);
    vec3 sphere=luna(d,satellite,edge,normalize(star+.027*vec3(.0,1.,.0)));
    float theta=atan(d.y,d.x);
    vec2 radial=vec2(cos(theta),sin(theta));
    float gap=(radius-r)/r;
    float angle=.71*progress;
    float plume=fbm(43.*spin(angle*.067)*radial+vec2(gap,.212*elapsed));
    float brush=fbm(179.*radial+vec2(-1.614*gap,.144*elapsed));
    float shear=noise(677.*radial+vec2(.26*elapsed,1.731*gap));
    float tail=.816*plume+.593*brush+.084*shear;
    float streamer=exp(-abs(gap)*(2.14+.811*cos(theta*2.4)+.499*shear));
    float radiance=streamer*pow(tail,2.3);
    float prominence=glow((radius-r-.00347)/.006)*pow(.173+plume,6.);
    vec3 c=night(d,.834,1.184)*.534+vec3(.002,.003,.014);
    c+=mix(vec3(.429,.727,1.242),vec3(1.183,.772,.513),glow(gap/.33))*radiance;
    c+=vec3(4.13,.47,.13)*prominence;
    c+=vec3(3.163,1.862,1.08)*(glow(gap/.019)+invstep(r-aa,r+aa,radius));
    c=mix(c,.341*sphere+vec3(.0009,.0014,.003),cover);
    vec2 knot=-normalize(satellite.xy+vec2(.001,0.))*r;
    vec2 v=d.xy-knot;
    float height=length(satellite.xy);
    float blaze=pow(smoothstep(.0069,.052,height),1.45);
    float diffraction=glow(v.y/.0013)*glow(v.x/.212)+glow(v.x/.0011)*glow(v.y/.091);
    c+=vec3(1.678,.763,.312)*blaze*(.469*diffraction+glow(length(v)/.086)+3.*glow(length(v)/.017));
    c+=vec3(.97,.771,.487)*pow(smoothstep(.901,1.,progress),2.1)*glow(radius/.316)*.754;
    film=vec4(c,1100.);
}
