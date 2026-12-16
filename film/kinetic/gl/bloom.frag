#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D composite;
void main() {
    vec2 d=.561/vec2(textureSize(composite,0));
    vec2 e=vec2(d.x,-d.y);
    vec3 c=.25*(texture(composite,uv+d).rgb+texture(composite,uv-d).rgb+
                 texture(composite,uv+e).rgb+texture(composite,uv-e).rgb);
    float peak=max(c.r,max(c.g,c.b));
    color=vec4(min(vec3(10.),c)*smoothstep(.087,.987,peak),1.);
}
