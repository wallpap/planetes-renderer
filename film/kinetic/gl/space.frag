#version 330
#include "lens.glsl"
#include "heavens.glsl"
in vec2 uv;
out vec4 film;
uniform vec3 milky,flare;

void main() {
    vec3 dir=ray(uv);
    vec3 field=night(dir,milky.x+.00091*t,milky.y);
    vec3 w=textureLod(billows,dir*.178+.44,.14).rgb;
    float dust=textureLod(billows,dir*1.19+1.11,.0).g;
    float band=glow((dir.x*.42+dir.y+.13*w.x+.067*w.z-.13)/.222);
    vec3 tint=mix(vec3(.014,.053,.164),vec3(.36,.114,.048),sat(milky.z));
    vec3 cloud=tint*(.034+band*.97)*(.153+.57*w.x+.49*w.y+.19*dust);
    vec3 source=normalize(sun);
    float angle=length(dir-source);
    vec3 c=field*(.731+.757*band)+cloud*skylight*2.81+.003;
    c+=direct*(.237*glow(angle/.371)+2.91*glow(angle/.063)+6.*glow(angle/.017));
    c+=flare*glow((dir.y+.07*dir.x)/.321);
    film=vec4(c,1300.);
}
