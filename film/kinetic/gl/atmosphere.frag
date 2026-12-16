#version 330
#include "lens.glsl"
in vec2 uv;
out vec4 sky;
uniform vec3 cloudBase, skyTop, skyEdge, solar, deck;
uniform sampler3D billows;

// A fixed hemispherical light probe. Trace the two decks as participating
// media once per lighting setup. A reflected ray sees the same cloud.
float layer(vec3 p, float altitude) {
    float height=window(.61,.84,1.41,2.27,altitude);
    vec3 field=p*vec3(.028,.073,.022)+vec3(.61,.83,.714)*deck.y;
    vec3 a=textureLod(billows, field, .0).rgb;
    vec3 b=textureLod(billows, field*2.93, .0).rgb;
    vec3 c=textureLod(billows,field*9.21,.0).rgb;
    float signal=.595*a.r+.21*a.b+.166*b.r+.136*(b.g-.5)+.061*c.r+.078*(c.g-.5);
    float haze=signal-(.967-deck.x)-.246*(1.-height);
    return sat(haze*5.1)*height;
}

void main() {
    float longitude=(uv.x-.5)*TAU;
    float altitude=uv.y*(.5*PI);
    vec3 dir=vec3(sin(longitude)*cos(altitude),sin(altitude),-cos(longitude)*cos(altitude));
    vec3 source=normalize(sun);
    float m=sat(dot(dir,source));
    float zen=dir.y;
    float angle=length(dir-source);
    float airMass=deck.z;
    float scatter=exp(-4.31*zen/airMass);
    float high=glow((zen-.15)/.196);
    vec3 air=mix(skyTop,skyEdge,scatter);
    vec3 warm=solar*(.388*glow(angle/.458)+.231*glow(angle/.167)+
                     .568*glow(angle/.076)+1.34*glow(angle/.026));
    air+=warm+solar*glow(zen/.116)*(.087+.217*pow(m,3.));
    air+=vec3(.036,.017,.033)*high*airMass*(1.-m);
    vec2 highCloud=dir.xz/(zen+.091);
    highCloud.x+=deck.y*.689;
    float filaments=fbm(highCloud*vec2(9.,56.)+3.12)+.13*fbm(highCloud*562.);
    float vapor=smoothstep(.481,.806,filaments)*high*(.183+.479*pow(m,4.));
    air+=vapor*(cloudBase*.477+solar*.124);
    // Approximate the curvature of the sea at long range.
    float near=1.27/(zen+sqrt(zen*zen+.0041));
    float far=4.48/(zen+sqrt(zen*zen+.01438));
    float ds=(far-near)/72.;
    float blue=hash(gl_FragCoord.xy);
    float trans=1.;
    vec3 clouds=vec3(.0);
    float phase=.281+.318*m*m+.534*pow(m,13.)+1.42*pow(m,72.);
    for(int i=0;i<72;i++) {
        float travel=near+(float(i)+blue)*ds;
        vec3 p=dir*travel;
        float h=p.y+.001604*travel*travel;
        float density=layer(p,h);
        if(density<.0041) continue;
        float shadow=layer(p+.113*source,h+.113*source.y)
                    +1.76*layer(p+.37*source,h+.37*source.y)
                    +2.97*layer(p+.798*source,h+.798*source.y)
                    +4.61*layer(p+1.42*source,h+1.42*source.y);
        float intercepted=1.-exp(-4.73*density*ds);
        float visibility=exp(-.728*shadow);
        float fillLight=.365+.339*smoothstep(.67,1.83,h)+.36*exp(-shadow*.196);
        float powder=1.-.571*exp(-density*6.1);
        vec3 value=cloudBase*fillLight+.11*skyEdge;
        value+=solar*(visibility*.794+.035*fillLight)*phase*powder;
        float depth=1.-exp(-travel*.036*airMass);
        value=mix(value,air*.822+skyEdge*.127,depth);
        clouds+=trans*intercepted*value;
        trans*=1.-intercepted;
        if(trans<.009) break;
    }
    sky=vec4(air*trans+clouds,trans);
}
