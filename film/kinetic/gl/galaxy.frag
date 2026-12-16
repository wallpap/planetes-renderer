#version 330
#include "lens.glsl"
#include "heavens.glsl"
in vec2 uv;
out vec4 film;
uniform mat3 attitude;
uniform vec4 spiral;
uniform float nova;
uniform float brilliance;

// All the density samples are taken on a camera ray in 3D disc coordinates.
// The same orthonormal basis places the individual stellar clusters.
vec4 luminousGas(vec3 point) {
    float r=length(point.xy);
    float theta=atan(point.y,point.x);
    vec3 cloud=textureLod(billows,point*vec3(1.34,1.34,1.84)+.451,.21).rgb;
    vec3 fine=textureLod(billows,point*vec3(4.21,4.21,3.41),.0).rgb;
    float luminous=3.38*log(.081+r);
    float angle=2.*(theta-luminous)+1.357*(cloud.x-.5);
    float arm=.5+.5*cos(angle);
    float branch=.5+.5*cos(2.*angle-.85);
    float width=exp(-.5*sq(point.z/(.019+.091*exp(-8.*r))));
    float mass=.057+.884*pow(arm,3.)+.451*pow(branch,5.);
    float density=width*mass*exp(-1.762*r)*invstep(.69,1.121,r);
    float spark=.632*cloud.x+.249*cloud.y+.319*fine.g+.118*fine.b;
    float blue=smoothstep(.041,.659,r+.21*cloud.b);
    vec3 color=mix(vec3(1.48,.531,.22),vec3(.147,.524,1.671),blue);
    float hot=smoothstep(.749,.986,spark);
    color+=vec3(1.,.317,.141)*hot*hot;
    color=mix(color,vec3(1.067,1.186,1.389),.471*hot);
    vec3 light=color*pow(sat(spark),3.)*(.187+1.01*hot);
    float lane=smoothstep(.551,.946,.5+.5*cos(angle-.94));
    float globule=smoothstep(.413,.783,cloud.b+.271*fine.g-.091);
    float absorb=.434*lane*globule*width*exp(-2.33*r);
    float bulge=glow(length(point*vec3(1.,1.,1.69))/.089);
    light+=vec3(1.31,.831,.41)*bulge*(.414+.369*spark);
    return vec4(light*density,absorb);
}

void main(){
    vec3 dir=ray(uv);
    vec3 start=transpose(attitude)*(eye-spiral.xyz)/spiral.w;
    vec3 look=transpose(attitude)*dir;
    vec3 c=night(dir,.81,-.312)*.653+vec3(.0004,.0011,.0076);
    float radial=length(cross(look,start));
    float dotCenter=-dot(look,start);
    float flank=glow(radial/.633);
    vec3 high=textureLod(billows,dir*.713+vec3(.113,.731,.426),.21).rgb;
    c+=vec3(.077,.033,.148)*pow(high.r,2.86)*flank;
    float surface=dotCenter+sqrt(max(0.,1.29-radial*radial));
    if(radial<1.144 && surface>.0) {
        float divisor=abs(look.z)<.0001?.0001:look.z;
        float mid=-start.z/divisor;
        float band=(.119+.115*glow(radial/.17))/abs(divisor);
        float a=max(0.,max(mid-band,dotCenter-1.126));
        float b=min(mid+band,surface);
        float stepLength=max(0.,b-a)/40.;
        float jitter=hash(gl_FragCoord.xy);
        float opacity=1.;
        vec3 gas=vec3(.0);
        if(b>a) {
            for(int k=0;k<40;k++) {
                float travel=a+(float(k)+jitter)*stepLength;
                vec4 s=luminousGas(start+travel*look);
                float delta=stepLength*15.72;
                gas+=s.rgb*opacity*delta;
                opacity*=exp(-s.a*delta*4.41);
            }
        }
        float disk=.614*glow(radial/.083)+2.23*glow(radial/.027)+5.632*glow(radial/.0096);
        float source=step(0.,dotCenter)*disk;
        vec3 core=vec3(1.481,.86,.416)*source*sqrt(opacity);
        c=c*opacity+brilliance*(gas+core);
        c+=vec3(.054,.081,.213)*brilliance*(1.-opacity)*.191;
        if(nova>=.0) {
            float shock=glow((radial-.571*nova)/(.006+.012*nova));
            float theta=atan(look.y*start.z-start.y*look.z,look.x*start.z-start.x*look.z);
            float filament=fbm(37.*vec2(sin(theta),cos(theta))+.31*nova);
            float energy=glow(nova/.379);
            c+=vec3(1.,.527,.177)*(1.71*filament+.073)*shock*invstep(.214,1.32,nova);
            c+=vec3(1.,.741,.53)*energy*glow(radial/.379)*1.432;
            c+=vec3(.654,1.741,2.114)*energy*filament*glow(radial/.193);
        }
    }
    film=vec4(c,1441.);
}
