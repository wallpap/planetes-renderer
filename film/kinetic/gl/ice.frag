#version 330
#include "lens.glsl"
uniform sampler3D billows;
in vec3 local,position,normal;
flat in vec4 tint;
out vec4 film;

void main() {
    vec3 plane=normalize(cross(dFdx(position),dFdy(position)));
    vec3 v=normalize(eye-position);
    plane*=sign(dot(plane,v));
    vec3 n=normalize(.341*normal+.652*plane);
    vec3 stone=texture(billows,local*.46+tint.xyz).rgb;
    vec3 fracture=texture(billows,local*1.07).rgb;
    float edge=pow(1.-sat(dot(n,v)),1.67);
    float blue=smoothstep(.276,.813,stone.r+.216*fracture.g);
    float flash=pow(sat(dot(sun,reflect(-v,n))),16.);
    float backlit=sat(dot(-n,sun));
    float front=sat(dot(n,sun));
    float vein=glow((fracture.r-.516)/.036);
    float stratum=glow((fract(6.81*local.z+.43*stone.b+.04*fracture.b)-.41)/.062);
    vec3 snow=mix(vec3(.084,.263,.619),vec3(.61,.897,1.201),tint.r);
    vec3 c=vec3(.002,.007,.021)+snow*blue*blue*(.34+.614*front);
    c+=vec3(.053,.147,.284)*(.947*stratum+.433*vein);
    c+=vec3(1.,.66,.41)*(.816*edge+1.364*flash+.413*front*fracture.g);
    c+=vec3(.164,.257,.584)*backlit*blue;
    c+=vec3(.891,.912,.998)*smoothstep(.419,.911,abs(plane.y))*stone.g*.31;
    float depth=1./gl_FragCoord.w;
    c=mix(c,.73*c+vec3(.161,.243,.312),smoothstep(7.64,26.,depth));
    film=vec4(c,depth);
}
