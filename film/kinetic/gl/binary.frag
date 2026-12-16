#version 330
#include "lens.glsl"
#include "heavens.glsl"
in vec2 uv;
out vec4 film;
uniform vec4 icebody,firebody;
uniform float contrast;

vec3 body(vec3 c,vec3 d,vec4 sphere,vec4 companion,vec3 tone,float spinRate,inout float z) {
    vec3 offset=sphere.xyz-eye;
    float range=dot(d,offset);
    vec3 nearest=range*d-offset;
    float radius=sphere.w;
    float miss=length(nearest);
    float edge=(miss-radius)/radius;
    if(range<.0 || edge>7.4)return c;
    float aa=.96*range/(focal*resolution.y*radius);
    vec3 axis=normalize(companion.xyz-sphere.xyz);
    float shading=sat(.677+.851*dot(normalize(nearest),axis));
    vec3 halo=.461*glow(edge/.062)*tone+.038*glow(edge/.463)*tone;
    halo+=.017*tone*glow(edge/1.894);
    if(edge<aa) {
        float depth=range-sqrt(max(.0,radius*radius-miss*miss));
        vec3 n=normalize(d*depth-offset);
        vec3 pos=n;
        pos.xz=spin(elapsed*spinRate)*pos.xz;
        vec3 h=textureLod(billows,pos*.147,.0).rgb;
        vec3 fine=textureLod(billows,pos*.772,.0).rgb;
        float veins=textureLod(billows,pos*3.714,.27).r;
        float cracked=glow((.591*h.r+.32*fine.x+.09*veins-.491)/.017);
        float heat=smoothstep(.49,.894,h.x+.157*fine.g);
        float angle=dot(n,axis);
        float grazing=1.-sat(dot(n,-d));
        vec3 stone=tone*(.019+.169*h.z+.581*heat+.714*cracked);
        vec3 top=stone*(.11+1.42*sat(angle))+.031*heat*tone;
        top+=tone*pow(grazing,3.)*1.23;
        top+=tone*pow(sat(dot(reflect(d,n),axis)),13.);
        c=mix(c,top,invstep(-aa,aa,edge));
        z=min(z,depth*dot(d,camera[2]));
    }
    return c+halo*shading;
}

void main() {
    vec3 d=ray(uv);
    vec3 background=night(d,1.477,.182);
    float y=d.y+.21*d.x;
    float hazeLight=glow(y/.146);
    vec3 wisps=textureLod(billows,d*.673+vec3(.13,.68,.34),.193).rgb;
    float clouds=smoothstep(.246,.818,wisps.r+.23*wisps.g);
    vec3 azure=vec3(.083,.47,1.28);
    vec3 amber=vec3(1.376,.29,.047);
    vec3 tint=mix(azure,amber,smoothstep(-.374,.31,d.x+.229*wisps.r));
    vec3 c=background*.731+vec3(.002,.006,.021)+tint*clouds*(.076+.321*hazeLight);
    c+=.176*hazeLight*wisps.g*tint;
    float depth=1327.;
    c=body(c,d,icebody,firebody,azure,.139,depth);
    c=body(c,d,firebody,icebody,amber,-.191,depth);
    gl_FragDepth=clipDepth(depth);
    film=vec4(c*contrast,depth);
}
