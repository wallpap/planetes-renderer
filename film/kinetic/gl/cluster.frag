#version 330
in vec4 emitter;
out vec4 film;
void main() {
    vec2 p=2.*gl_PointCoord-1.;
    float r2=dot(p,p);
    float core=exp(-5.443*r2)+.087*exp(-1.529*r2);
    film=vec4(emitter.rgb*emitter.a*core,0.);
}
