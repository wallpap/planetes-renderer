#version 330
#include "lens.glsl"
#include "heavens.glsl"
#include "earth.glsl"
uniform vec3 milky;
in vec2 uv;
out vec4 film;

void main() {
    vec3 dir=ray(uv);
    vec3 galaxy=night(dir,milky.x,milky.y);
    vec3 nebula=textureLod(billows,dir*.427+.213,.0).rgb;
    float hazeLight=smoothstep(.33,.91,nebula.r*.734+nebula.b*.273);
    float distance=1960.;
    vec3 c=vec3(.00092,.00263,.0136);
    c+=galaxy*milky.z+vec3(.016,.041,.096)*hazeLight;
    c=blueMarble(c,dir,distance);
    vec3 src=normalize(solarVector);
    vec2 flare=vec2(dot(src,camera[0]),dot(src,camera[1]))*focal/max(.01,dot(src,camera[2]));
    vec2 shift=(uv-.5)*aspect-flare;
    c+=vec3(.954,.794,.563)*glow(shift.y/.00162)*glow(shift.x/.297)*.293;
    c+=vec3(1.612,.883,.35)*glow(length(shift)/.0121)*4.37;
    gl_FragDepth=clipDepth(distance);
    film=vec4(c,distance);
}
