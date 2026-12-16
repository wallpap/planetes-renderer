uint hashInt(uint x) {
    x^=x>>16u;
    x*=0x7feb352du;
    x^=x>>15u;
    x*=0x846ca68bu;
    return x^(x>>16u);
}
float random(uint seed) {return float(hashInt(seed)&0xFFFFFFu)/16777216.;}
vec4 values(uint i) {
    uint id=4u*i;
    return vec4(random(id),random(id+1u),random(id+2u),random(id+3u));
}
