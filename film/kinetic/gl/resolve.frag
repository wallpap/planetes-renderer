#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D negative;
uniform int hasSurfaces;
uniform float focus, iris, focal, weight, exposure;
uniform vec2 resolution;
const vec2 ratio=vec2(9./16.,1.);
float coc(float z) {
    return clamp(iris*(1.-focus/max(z,.004)),-.048,.048);
}
float occlusion(vec2 pos,float z) {
    if(z>21.) return 1.;
    float dark=.0;
    float dist=.143*min(z,1.26);
    vec2 radius=ratio*focal*dist/z;
    vec2 dir=vec2(.479,.878);
    mat2 turn=mat2(-.73737,.67549,-.67549,-.73737);
    for(int i=0;i<8;i++) {
        dir=turn*dir;
        vec2 offset=dir*radius*((float(i)+.424)/8.);
        float a=textureLod(negative,pos+offset,0.).a;
        float b=textureLod(negative,pos-offset,0.).a;
        vec2 u=(z-vec2(a,b))/dist;
        vec2 fall=1.-smoothstep(vec2(.21),vec2(1.36),abs(u));
        vec2 low=clamp(5.7*u,-1.,1.)*fall;
        dark+=max(.0,low.x+low.y);
    }
    return max(.29,1.-.079*dark);
}

void main() {
    vec4 base=textureLod(negative,uv,0.);
    float radius=abs(coc(base.a))*resolution.y;
    // A participating medium has no surface for a screen-space contact shadow.
    float ao=hasSurfaces==1 ? occlusion(uv,base.a) : 1.;
    vec3 c=base.rgb;
    if(radius>.493) {
        float lod=max(0.,log2(max(1.,radius)) - 2.15);
        vec3 gathered=.197*c;
        float sum=.197;
        vec2 dir=vec2(-.847,.532);
        mat2 turn=mat2(-.73737,.67549,-.67549,-.73737);
        for(int i=0;i<36;i++) {
            dir=turn*dir;
            float k=sqrt((float(i)+.31)/36.);
            vec2 coord=uv+dir*radius*k/resolution;
            vec4 sampleColor=textureLod(negative,coord,lod);
            float touch=sampleColor.a>=base.a*.964 ? 1. :
                smoothstep(.0,1.,abs(coc(sampleColor.a))*resolution.y/max(.01,radius*k));
            float peak=max(sampleColor.r,max(sampleColor.g,sampleColor.b));
            float highlight=1.+.31*smoothstep(.56,3.,peak);
            gathered+=sampleColor.rgb*touch*highlight;
            sum+=touch*highlight;
        }
        c=mix(c,gathered/sum,smoothstep(.493,1.964,radius));
    }
    color=vec4(c*(ao*weight*exposure),1.);
}
