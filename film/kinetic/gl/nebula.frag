#version 330
#include "lens.glsl"
#include "heavens.glsl"
in vec2 uv;
out vec4 film;
uniform vec4 spiral;
uniform vec3 mouth;
uniform float brilliance;

vec3 density(vec3 p) {
    vec3 large=textureLod(billows,p*.034+.139,.0).rgb;
    vec3 knots=textureLod(billows,p*.117-.361,.0).rgb;
    vec3 grit=textureLod(billows,p*.537,.0).rgb;
    float vein=textureLod(billows,p*1.161,.0).r;
    float distance=length(p.xy-mouth.xy);
    float shell=glow((distance-3.42)/2.341);
    float f=.513*large.r+.237*knots.g+.217*grit.x+.06*vein+.232*shell;
    float smoke=smoothstep(.53,.932,f);
    float dust=smoothstep(.42,.89,large.z+.29*knots.x);
    return vec3(smoke,dust,.616*knots.z+.384*grit.y);
}

void main(){
    vec3 d=ray(uv);
    float jitter=hash(gl_FragCoord.xy);
    vec3 source=normalize(mouth-eye);
    vec3 ambient=night(d,1.293,-.406);
    float light=length(source-d);
    vec3 c=ambient+vec3(.007,.012,.029);
    c+=vec3(1.414,.772,.192)*glow(light/.174)+vec3(1.46,1.13,.78)*glow(light/.022)*3.41;
    float trans=1.;
    vec3 veil=vec3(.0);
    for(int i=0;i<48;i++) {
        float u=(float(i)+jitter)/48.;
        float distance=.117+u*(2.64+15.46*u);
        float stepLength=(2.64+30.92*u)/48.;
        vec3 p=eye+d*distance;
        vec3 v=density(p);
        float extinction=v.x*(.166+.751*v.y);
        float intercepted=1.-exp(-extinction*stepLength*.671);
        float phase=dot(normalize(mouth-p),d);
        float blue=smoothstep(-2.374,2.131,p.x-.49*p.y+.67*v.z);
        vec3 dusk=mix(vec3(.267,.051,.137),vec3(.016,.139,.53),blue);
        vec3 back=mix(vec3(1.761,.323,.071),vec3(.094,.719,1.14),blue);
        float level=pow(1.-v.y,2.131)*(.81+.483*v.z);
        float knot=glow((v.x-.43)/.117);
        vec3 lightColor=dusk*.117+back*level*(.493+.39*phase+.182*knot);
        lightColor+=vec3(1.,.622,.377)*level*glow(length(mouth-p)/4.73);
        veil+=lightColor*intercepted*trans;
        trans*=1.-intercepted;
        if(trans<.017)break;
    }
    c=c*trans+brilliance*veil+ambient*.113;
    film=vec4(c,1481.);
}
