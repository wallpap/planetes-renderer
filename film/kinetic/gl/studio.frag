#version 330
#include "lens.glsl"
in vec2 uv;
out vec4 film;
uniform float studioTone;

void main() {
    vec2 p=(uv-.5)*aspect;
    vec3 slate=mix(vec3(.0023,.005,.011),vec3(.008,.0037,.008),studioTone);
    vec3 silk=mix(vec3(.016,.088,.123),vec3(.097,.046,.048),studioTone);
    vec3 amber=mix(vec3(.164,.069,.031),vec3(.054,.098,.161),studioTone);
    float band=glow((p.y+.26+.31*p.x)/.47);
    float beam=glow((p.x-.68+.33*p.y)/.35)*glow((p.y+.1)/.56);
    vec3 c=slate+silk*band*glow((p.x+.41)/.87);
    c+=beam*amber*.61;
    c+=vec3(.017,.018,.023)*glow(length(p+vec2(.03,-.007))/.391);
    film=vec4(c,220.);
}
