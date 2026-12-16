uniform mat4 projection, lightProjection;
uniform mat3 camera;
uniform vec2 resolution;
uniform vec3 eye, sun, direct, skylight, fill, haze;
uniform float focal, t, elapsed, progress, mist, shadowSize;
uniform vec3 sound, radio;
uniform sampler2D randomMap;
uniform int lampCount;
uniform vec4 lamps[4];
const vec2 aspect = vec2(16./9., 1.);
const float PI=3.14159265;
const float TAU=6.28318531;
float sat(float x) {return clamp(x,0.,1.);}
float sq(float x) {return x*x;}
float glow(float x) {return exp(-x*x);}
float invstep(float a,float b,float x) {return 1.-smoothstep(a,b,x);}
float window(float a,float b,float c,float d,float x) {
    return smoothstep(a,b,x)*invstep(c,d,x);
}
float luma(vec3 c) {return dot(c,vec3(.2126,.7152,.0722));}
mat2 spin(float a) {
    float cs=cos(a),sn=sin(a);
    return mat2(cs,sn,-sn,cs);
}
vec3 ray(vec2 v) {
    return normalize(camera * vec3((v-.5)*aspect, focal));
}
// Analytic surfaces and mechanical parts share one depth buffer.
float clipDepth(float z) {
    vec4 p=projection*vec4(eye+camera[2]*z,1.);
    return .5+.5*p.z/p.w;
}
vec3 lampLight(int i,vec3 p,out vec3 direction) {
    vec4 lamp=lamps[2*i];
    vec3 offset=lamp.xyz-p;
    float distance2=max(.000001,dot(offset,offset));
    direction=offset*inversesqrt(distance2);
    float radius2=lamp.w*lamp.w;
    return lamps[2*i+1].rgb*radius2/(radius2+distance2);
}
float noise(vec2 p) {
    vec2 f=fract(p);
    vec2 x=floor(p)+.5+f*f*(3.-2.*f);
    return textureLod(randomMap,x/512.,0.).r;
}
float fbm(vec2 p) {
    mat2 oct=mat2(1.723,1.136,-1.136,1.723);
    float f=.488*noise(p);
    p=oct*p; f+=.262*noise(p);
    p=oct*p; f+=.139*noise(p);
    p=oct*p; f+=.073*noise(p);
    p=oct*p; f+=.038*noise(p);
    return f;
}
float hash(vec2 p) {
    vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
vec3 air(vec3 c,float distance) {
    return mix(c,haze,1.-exp(-mist*max(0.,distance)));
}
vec2 spherical(vec3 v) {
    return vec2(.5+atan(v.x,v.z)/TAU,.5-asin(clamp(v.y,-1.,1.))/PI);
}
