uniform sampler2DShadow shadows;

float visibility(vec3 p,vec3 n) {
    float tilt=1.-max(dot(n,sun),.0);
    float texel=1./float(textureSize(shadows,0).x);
    vec3 q=(lightProjection*vec4(p+n*shadowSize*texel*(1.17+1.91*tilt),1.)).xyz*.5+.5;
    if(any(greaterThan(abs(q-.5),vec3(.499)))) return 1.;
    q.z-=texel*(.196+.17*tilt);
    vec3 d=vec3(texel*.773,texel*.773,0.);
    return (texture(shadows,q+d)+texture(shadows,q-d)+
            texture(shadows,q+d.xzz-d.zyz)+texture(shadows,q-d.xzz+d.zyz))*.25;
}
