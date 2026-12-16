#version 330
in vec3 light;
out vec4 color;
void main() {
    vec2 d=gl_PointCoord*2.-1.;
    float r=dot(d,d);
    color=vec4(light*(exp(-10.*r)+.083*exp(-3.21*r)),0.);
}
