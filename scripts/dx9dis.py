#!/usr/bin/env python3
"""Tiny Direct3D 9 shader-model 2/3 bytecode disassembler (enough to read DBXV1 toon shaders)."""
import struct, sys

OPS = {0:"nop",1:"mov",2:"add",3:"sub",4:"mad",5:"mul",6:"rcp",7:"rsq",8:"dp3",9:"dp4",10:"min",11:"max",
12:"slt",13:"sge",14:"exp",15:"log",16:"lit",17:"dst",18:"lrp",19:"frc",20:"m4x4",21:"m4x3",22:"m3x4",
23:"m3x3",24:"m3x2",25:"call",26:"callnz",27:"loop",28:"ret",29:"endloop",30:"label",31:"dcl",32:"pow",
33:"crs",34:"sgn",35:"abs",36:"nrm",37:"sincos",38:"rep",39:"endrep",40:"if",41:"ifc",42:"else",43:"endif",
44:"break",45:"breakc",46:"mova",47:"defb",48:"defi",64:"texcoord",65:"texkill",66:"tex",
81:"def",82:"texldl",66:"texld",79:"setp",80:"texldd",83:"cmp",88:"cmp",89:"bem",90:"dp2add",91:"dsx",92:"dsy",93:"texldd",94:"setp",95:"texldl",96:"breakp"}
OPS.update({0x51:"def",0x58:"cmp",0x5A:"dp2add",0x5B:"dsx",0x5C:"dsy",0x5D:"texldd",0x5E:"setp",0x5F:"texldl",0x42:"texld"})
RT = {0:"r",1:"v",2:"c",3:"t",4:"oPos",5:"oD",6:"oT",7:"rastout",8:"attrout",9:"oC",10:"oDepth",11:"s",12:"",13:"",14:"",15:"",16:"i",17:"b"}
RT[3] = "t"  # in ps: texture reg; in vs: address a
SW = "xyzw"


def reg(tok, ps):
    t = ((tok >> 28) & 7) | (((tok >> 11) & 3) << 3)
    n = tok & 0x7FF
    name = RT.get(t, f"?{t}")
    if t == 3 and not ps: name = "a"
    if ps and t == 6: name = "t"
    if t == 8: name = "o"
    if ps and t == 1: name = "v"
    if ps and t == 9: name = "oC"
    return f"{name}{n}", t


def swz(tok):
    s = "".join(SW[(tok >> (16 + 2 * i)) & 3] for i in range(4))
    for k in range(4, 1, -1):  # trim repeats
        pass
    return "." + s if s != "xyzw" else ""


def wmask(tok):
    m = (tok >> 16) & 15
    return "." + "".join(c for i, c in enumerate("xyzw") if m >> i & 1) if m != 15 else ""


MODS = {1:"_sat",2:"_pp",4:"_centroid"}
SRCMOD = {0:"{}",1:"-{}",2:"{}_bias",3:"-{}_bias",4:"{}_bx2",5:"-{}_bx2",6:"1-{}",7:"-{}x",8:"{}_x2" ,9:"-{}_x2",10:"{}_dz",11:"{}_dw",12:"abs({})",13:"-abs({})",14:"!{}"}


def dis(buf):
    ver = struct.unpack_from("<I", buf, 0)[0]
    ps = (ver >> 16) == 0xFFFF
    out = [f"{'ps' if ps else 'vs'}_{(ver>>8)&255}_{ver&255}"]
    p = 4
    ctab = None
    while p < len(buf):
        tok = struct.unpack_from("<I", buf, p)[0]
        op = tok & 0xFFFF
        if op == 0xFFFE:
            ln = (tok >> 16) & 0x7FFF
            if buf[p + 4:p + 8] == b"CTAB": ctab = buf[p + 8:p + 4 + ln * 4]
            p += 4 + ln * 4
            continue
        if op == 0xFFFF: break
        ln = (tok >> 24) & 15
        args = struct.unpack_from("<%dI" % ln, buf, p + 4)
        p += 4 + ln * 4
        name = OPS.get(op, f"op{op}")
        if name == "def":
            out.append(f"def {reg(args[0],ps)[0]}, " + ", ".join(f"{struct.unpack('<f',struct.pack('<I',a))[0]:g}" for a in args[1:5]))
            continue
        if name == "dcl":
            r, t = reg(args[1], ps)
            use = args[0] & 31
            out.append(f"dcl_{['position','blendweight','blendindices','normal','psize','texcoord','tangent','binormal','tessfactor','positiont','color','fog','depth','sample'][use] if use<14 else use}{(args[0]>>16)&15 if False else ''} {r}{wmask(args[1])}")
            continue
        parts = []
        i = 0
        has_dst = op not in (27,28,29,30,38,39,40,41,42,43,44,45,25,26,0)
        if has_dst and args:
            r, t = reg(args[0], ps)
            parts.append(r + wmask(args[0]))
            name += MODS.get((args[0] >> 20) & 15 & 7, "") if (args[0] >> 20) & 15 else ""
            i = 1
        for a in args[i:]:
            r, t = reg(a, ps)
            s = SRCMOD.get((a >> 24) & 15, "{}").format(r + swz(a))
            parts.append(s)
        out.append(f"{name} " + ", ".join(parts))
    names = []
    if ctab:
        # D3DXSHADER_CONSTANTTABLE
        _, cr, _v, nc, ci = struct.unpack_from("<IIIII", ctab, 0)
        for k in range(nc):
            no, rs, ri, rc, _r, ti, dv = struct.unpack_from("<IHHHHII", ctab, ci + k * 20)
            nm = ctab[no:ctab.index(b"\0", no)].decode()
            names.append(f"// {nm}  {'bifs'[rs] if rs<4 else rs}{ri} x{rc}")
    return "\n".join(names + out)


if __name__ == "__main__":
    print(dis(open(sys.argv[1], "rb").read()))
