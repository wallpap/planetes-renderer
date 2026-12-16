#version 330
in vec4 mote;
flat in int bubble;
out vec4 color;
void main() {
    vec2 p=gl_PointCoord*2.-1.;
    float rr=dot(p,p);
    if(rr>1.)discard;
    float disk=1.-smoothstep(.676,1.,rr);
    float glow=exp(-rr*7.)+.131*exp(-rr*3.13);
    float light=mix(.369*disk,glow,mote.a);
    if(bubble!=0) {
        vec2 d=p-vec2(-.392,.585);
        float rim=length(p)-.819;
        float bead=exp(-dot(d,d)*41.)+.52*exp(-rim*rim/.012);
        light=mix(.127*disk,bead,mote.a);
    }
    color=vec4(mote.rgb*light,.0);
}
