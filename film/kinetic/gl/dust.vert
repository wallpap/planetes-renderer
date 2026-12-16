#version 330
#include "lens.glsl"
#include "seeds.glsl"
uniform sampler2D negative,writing;
uniform vec4 region,velocity;
uniform float weight,focus,iris;
uniform int kind;
out vec4 mote;
flat out int bubble;

vec3 erase(vec4 seed,vec4 r,out float power) {
    float contact=textureLod(writing,seed.xy,.0).r;
    vec2 p=(seed.xy-.5)*vec2(4.62,1.54);
    float arrival=64.11+.974*p.y+.136*sin(2.41*p.x+64.11*.74);
    float age=t-arrival+.086*r.z;
    float life=.592+.861*seed.w;
    power=contact*window(.01,.171,life*.54,life,age);
    p+=age*vec2(.278*r.x,.32+.481*r.y);
    float rise=.019+(.061+.286*seed.z)*sin(PI*sat(age/life));
    return vec3(p.x,rise,p.y);
}

void main() {
    uint id=uint(gl_VertexID)+1127u*uint(kind);
    vec4 seed=values(id);
    vec4 r=values(2311u+id);
    vec4 phase=values(32652u+id);
    float radius=region.w;
    float power=1.;
    float age=fract(seed.y+t*(.021+.053*r.x));
    vec3 drift=velocity.xyz*t;
    vec3 base=fract(seed.xyz+drift);
    vec3 p=region.xyz+radius*(2.*base-1.);
    float size=.0026*radius*(.156+1.12*sq(r.y));
    if(kind==0) {
        p.y=region.y+radius*(2.*age-1.);
        p.xz+=.074*radius*vec2(sin(t*.91+r.z*27.),cos(t*.71+seed.w*44.));
        power=window(.0,.23,.76,1.,age)*.511;
    } else if(kind==1) {
        p.y=region.y+radius*(2.*age-1.);
        p.x+=radius*.023*cos(t*2.9+31.*seed.z);
        size*=1.64+6.94*pow(phase.x,5.);
        power=window(.0,.16,.82,1.,age);
    } else if(kind==2) {
        p=erase(seed,r,power);
        size*=2.41;
    } else if(kind==3) {
        age=fract(seed.y+t*(.877+.414*r.y));
        vec3 v=vec3((r.x-.5)*1.21,1.37*seed.w+.25,-.68+r.z*.49);
        p=region.xyz+radius*(age*v-vec3(.0,1.87*age*age,.0));
        p.x+=radius*(seed.x-.5)*.4;
        power=smoothstep(.0,.032,p.y)*window(.0,.024,.71,.96,age);
    } else if(kind==4) {
        age=fract(seed.y+t*(.17+.138*r.x));
        p.y=region.y+radius*age*(.45+.89*seed.w);
        p.xz+=age*radius*vec2(.297+.154*sin(4.*age+13.*r.x),-.21+.18*sin(14.*r.y+age*2.5));
        power=window(.0,.147,.73,1.,age);
        size*=2.167;
    } else if(kind==5 || kind==6) {
        float u=2.*seed.y-1.;
        float angle=TAU*seed.x+(kind==5 ? .47:-.37)*elapsed;
        float ring=sqrt(1.-u*u);
        vec3 normal=vec3(ring*cos(angle),u,ring*sin(angle));
        float height=.061+pow(seed.z,2.)*(.92+.19*cos(angle*3.+t));
        p=region.xyz+radius*(1.+height)*normal;
        size*=3.76;
        power=.87*exp(-1.73*height);
    } else if(kind==7 || kind==8) {
        float lag=.38*seed.z*seed.z;
        float arc=region.y-lag*11.67;
        float scatter=.082+lag*1.17;
        p=vec3(region.z*cos(arc),region.z*sin(arc),5.-23.31*(region.x-lag));
        p+=scatter*(seed.w*2.-1.)*normalize(r.xyz-.5);
        power=(1.-smoothstep(.06,.38,lag))*.76;
        size*=4.13;
    }
    float hue=phase.z;
    vec3 warm=mix(vec3(.94,.812,.617),vec3(1.641,.697,.144),hue);
    vec3 cool=mix(vec3(.317,.831,1.14),vec3(.87,1.1,1.261),hue);
    vec3 color=mix(cool,warm,smoothstep(.202,.69,r.w));
    if(kind==1)color=cool;
    if(kind==3)color=vec3(.841,.917,1.187);
    if(kind==5 || kind==7)color=cool;
    if(kind==6 || kind==8)color=warm;
    float scintillation=.183+.87*pow(.5+.5*sin(6.283*seed.w+t*(.7+3.43*phase.y)),3.);
    vec4 projected=projection*vec4(p,1.);
    float z=max(.017,projected.w);
    vec2 screen=.5+.5*projected.xy/z;
    float nearest=textureLod(negative,screen,.0).a;
    float visible=smoothstep(-.013,.014,nearest-z)*smoothstep(.11,.661,z);
    float softness=abs(iris*(1.-focus/z))*resolution.y;
    float core=clamp(size*focal*resolution.y/z,1.19,43.);
    float width=clamp(core+softness*1.96,1.,126.);
    float strength=core/width;
    bubble=int(kind==1);
    mote=vec4(color*visible*weight*power*velocity.w*scintillation*strength,strength);
    gl_PointSize=width;
    gl_Position=projected;
    if(visible*power<.0001)gl_Position=vec4(-4.,-4.,0.,1.);
}
