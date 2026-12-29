# Pacote 76 - primeiro upgrade do PDF de sugestoes
# (inkverse-sugestoes, 59 itens): itens 1 a 4 do player,
# todos recomendados no PDF.
# 1. Controles por fone e Bluetooth (tocar, pausar, pular,
#    proximo/anterior, buscar) pela sessao de midia do
#    Android, sem dependencia nova.
# 2. Controles na tela de bloqueio e na notificacao
#    (titulo, botoes -10s/+10s, tocar/pausar, proximo).
# 3. Pausar quando o fone/Bluetooth desconectar, pra nao
#    tocar alto no alto-falante.
# 4. Audio com a tela apagada: sair do app ou apagar a
#    tela nao pausa; o video desliga (vid=no) e so o
#    audio continua, com os controles acima. Voltar
#    religa o video.
# Interruptores em Configuracoes -> Player, ligados por
# padrao; textos novos como recurso de idioma (ingles na
# base, portugues em pt-rBR e pt), seguindo o pacote 75.
# Construido sobre o main com 11-75 aplicados, sem
# desfazer nada. Idempotente e de estado parcialmente
# aplicado: trecho ja aplicado e reconhecido e pulado.

import base64
import os
import sys
import zlib

RAIZ = os.getcwd()

DIFF = zlib.decompress(base64.b85decode(
    "c-rkfS#u&cx9{^S6sqo5P=g!eb?l5i!I(*?u?+>-lRQy^7Fco9BE8t-q~_uNrtc@@kKJ=5^}c|?lca8ihrx8~EIK+mo0c*8Y({o="
    "=G-H+L6^&h>r5L9%I(Il^pQ50-*})lHCbcnFqhdL^|-Jb3*oSa%RG<UbGPA69med&Q2*{*^qDzB`OtXq$mHALeZy^&eIZ9D2gmgA"
    "&@jxs{mJ3+JJQ_UJvumev$M1Ft$Ot4?c2BCtXDt$Kz5qVgZdG9i(mUk1fH1GqeM)8WmAvj0g_XAOr7aHomebrK>m0`ias9qEJn_V"
    ">p9SLz+B-wQ&znm80v{@aQk7r;5Mh8@6a(7W9m56^{6wZ;|cy<s~4kp{mFV1a`28#Hul(JDaH!{O$+J3^S61=`wp8ihuKqRM1OVx"
    "qcMEq-t<0tSj|U(pJmtxx}YQ-!g1;r1LDU(=(eyuM_A0g<|e1rDg0z#ydtJc#-yB9N}khz>Ubt>HlA2M^Mvs3OURb7R6LHa!qph?"
    "Z@}3<eB}Gocd647m&}EZ!<41YNBI7$RA4E|<IFN62BhHsUL`2z>;I=3w0x6`5wmD(N$1r3%S-@8x-jJyU_~vk+=}|&JNEfJZ9eWR"
    "pQV52>co$Z@R!v$=DHz}N2mAvSuA+N=Z&S*iH1^**3{#V+<RUf?yQAFhc=Uw=DXR^#4z5`37s9z)(>sgqp~`TSq~3}EJyD!Vu62;"
    "F<#-|z8w&!Z90ORUkn)erEr<y__oIv%vksyMk-gro(~~NV!hd$bz#<S@2~}1OqjEN%eDZ8fY6Bzr(((8yj>UWb_wwrGbLxMsX-uk"
    "N5KOYxAeKuviRIyKm=LZ>RN#Aa_AzC!2U@ShhYC?uYMxO0IZE;Q;W=eTU)TM{qV>f7bdTq6pz#)7MnBMq~NQ7BFsrLc_u->$R8vr"
    "^y-XSE~}BR5j<P;`SQg;5br(Gk(ffKL<{(IFIk^D@Mb+k(kwI@q<iz}t}_^RNY(Y{fK)J-9Mn$9BR82KrtXs<t{}|*&8M~}LRdkh"
    "Q6e62K|rR260}W3+olFv5SPt;V32^~+rm(g$i74`y}T)gs!bo8yi^PhL_rIT6n>=kJq8KW7o%WH?t&5s_lko|lhBa`Orm*@ZQpk^"
    "<d9mA;{3b{5x4h@Z>qJLN<wx|j_b`6Oha~?_5H)uI;9ALY=@Nl1Ox}B1%?JB+2?&278wB$MqD6C4RR+ePxz-=3?S_gUg?J%8j!6)"
    "IuZj6S?^{%9QFFdrZBwRU4qUSE42X!HyG_`phGY{;6&+49k}C8Lq2o@oj`Ju`BM@pP(sN_6@H%CqK4fQF>)~HZ9nk70414mNf;3W"
    "Zej}$rty?cfeeFR1cM?&N#lyo*z|d7vCbn{gU$?odDZZtA)gvrEHxPOonXw1=hzwf4!HIlpTiLS=Rf4TDdb-*Fz5Iya=DK%%z6Y?"
    "fFwLEn7KBEC<}alUIMxho^Xsg^ZE|hSjT(55FiF>S1TxBR;iJ*Ga~go3Hudcdd?-AQQz|POh_^t2-}g77w{Z#4-CV*8J{bSHE1d_"
    "i_nw_Er#v8B&mo~so74o7ClMmB@%}2b4remK`|k@wcP~=Oo84d;PeCvl@GLWboaeduPL*93)qq`jA+#Pj8uz;3f1H7It_EWSWAy("
    "Vwm-)x`m@!hrare<&p!M<RvwD$bp<-fn!Q?FNeIy3ZF@0$;K<#9m-g>S^=EEYsD6oTAV@6_SctA$<|<$5qcrp*yV6QUea4NTN171"
    "=&q38%f&){FD01NK*oj_IVhe@nZ72tDw~Blrs1Wk7<y6Z<@Vp5$XeUM?n(V*Z@s`t88R$RIboS6nDiinQjgSxX}k}UUnb<_A}r7("
    "os!AO#1g;xj4PKAIfw-aMcN@4`@s80?u7-WLVBhk%O={TkREy-!~iY`nk^zH=#m9<7w`q0o+6*vWFjQXrgDSY)1p*NHsdyTq&}+p"
    "mdfr=iI#Ro?PH@2{@!=&)b!6aQo-A$(tGmVnd+WXBh-?Eq*$odQnNipA*P})RhEEW3`M|Az)bWel^SV}(V7c~q6>{T{~Cmo%E>xX"
    "iY?EF-?1Pro>>69S+OTWV#KD1Y=|zf(jm4$%xmFGjY)zl^j2#j(LuL+O1id3cFtpRM;z7QeJvx$r6a!Zg;<LU%vlh65Cd16$xfpI"
    ";KJDi(@qlA#CO*pTo*i`xQ3o%UYzK9)?1stgXZAcCFf)}>n(ti#s`WQVusw2IaAiPtGieA2t_SB<BI1aesuH-lfY?1Lqm;Bezm4r"
    "4H(%WkhgM0ku<QFv0H;V0>fM_D)oc_1@FTy<h)Py>MLO|RaQE|d^*ZbfayfrSyK9{xQsniN@`l6FjW5yDFN+f%j$3yI&p>Nd#ng~"
    "E&I6GPbWkhDM-d(#uRy)Sk3^LK#Qxs!|TcTI@vZGcCOnPKelgKF}`vKam4^8S7H>|f-%%3TIinst4J^NOZ?=l5N*`q0@wmd7>w9n"
    "YvOQ>eyDaW9}M-p0Eh|<o)F-Vw0A+XTnMFBE+kmmjg-Q*wBeVKS(i~xQ|2*}WYR}exmOCOti6IvTmEuxwRu<EW^8>a?1i-F5;ASt"
    "3;9hOB9+PBfMUnvmgJPX<StB5EZXS&qGXx~TeU_fl5F<DusBRn%t%xCuPB6h_srDTBV<Vg^-R<gdy;2-J?{Bdyb-nef{oHoADJbl"
    "+@xlp_K6OqJ3&#r{P&EDQN(asL_|Iq9(`cl8OVZr26u0ScL90QLp77P;OE1sMq&u3g9WgR5mpNzip+|pskks9tF*-}a%_=XKPz-@"
    "k?^2VMv^g&gAS{l1VeU;Cghsg{zuBcP)JweSyz69o(Lyo@j|%upknMQJT>6KVva^C{bcPmR#fEBZ?l{dAb4Z5Co<y}11Am=(@Q97"
    "fn`^H48t_1%{{s&S5_J(du%ATv&H&INFI~S-TE$MnDzZb%rD=(UDD|ToioCGL*X$(JXqCNcwp>O3lIiyV%+Fd5I2^rY|y@^w#}@S"
    "?XH1~Ig-q2*N4Fd$J&+tCeuQ?N!v3n96?PC8V793_+t*Ppk-S**24EI2&vZ}IXan4qXk2uU*o^m%%iw#rl5_>To*d7+78u^6-{wm"
    "CopnqnJ3*=xW<LgEi>;$Up#?A<jWY>a~xJQB5ko)(nuJQnn)mwM}aZkd}kZU)!7^f+3I?LYE@F1Q1$YlHVyM-A;UdWNT`<X6KN5Y"
    "iYzkd7Bl+0t}+k?e}r`n30IXtNRUj|m8Zv2xvsCrs~xhw0l}pNjMX^4C&@y&s=ow2fazL=A;EMUlUoD<i@A`c)knaKf4JQB*n&zx"
    "U<9}b%lAM__+&yI-?|5_6Cf?UvLP`+*dd`H;t@NLiDN8LGswutH6urOY!24+6hs9r<^t<Z_sG?6KCer-sB>ZMI;=9|s!4pE06G@d"
    "rKT2j-LkM&2d}53orq$W4u8a4Gb$5gqR_B_qd{Wfr%cG<$A=tjI^aAd;8u3d$*s-3+*W;EC0fxeh$mO$Lq&pCz}bq1DneXMS%-rw"
    "8>&DMnqjUUZyH82iT2B7JDpnKoVNl)9T>$lpq^%DByOmx5xP351XH<EOM^Q^g@0zON}MGDv*?j_Z05{4Jtc8lWqgKE>Pk!>K489="
    "pJX8hrhqXJ3mL;8cleAmYsj2Op4l)GH0$?1cLw8OXK>eTcj6%oq3#Egw47mmSke1nfNKv}OrcM7qu&~gx~;46=hmmr_^Q|blnSUq"
    "5uPg78_%(8ALKYa%gPjZH@$VFEqvhLOx52~p?y}?4tU3<CsPl-n-eBn+I3cw(LFqII2a}j;)JamRWnmuPt{<S=GIXIb;#CW*GQwE"
    "zyy-2qGDhoD(qTOy`<G{^~SBMQD<<|8sOxJ=5)1I0&>^88U+AyZdZ4jyJY~ayVgxR2~iHvAM}3iUiUPBvI?avwQisn-CocOZ6At2"
    "z^bDeZG`?W@<6!Mt%~zYhZaKPYM=C$(yO2YjC&WOATLb>EOG@cGifq=)LQLPw|6sc-ClNk<BLwacip}DaeUM34u8SE{!t7XmgKYk"
    "qZS(ZA_;wcNuerAT5~)Y1g4;hOgpDUoQei3=DHvcW**F7;qW;}4;rtnmZ&|FQD^|4!dwk-)B?MZ?a$1jb2o%AK3=tc9HX@Fx}#sl"
    "Ly+=SXN<cTM8WXn!nLnDtpS3SR`n86Kx-5%M&uN{VqPTsayRE$Va+K?Rq}n?zif><<M!=f(772Eb~OjGdwqR7YF%7)QiS5Ql57bj"
    "R1pqtI6f#P!>gPtF8{QtWnpZeBc;$z$33tS0u-9Sl-<VothjMl8jV@##6p!0u=1-IiT<zR1J|{-VkDT}+j25|;LDM?0rlICoxp~_"
    "4nKW|J#yi@Tk#ZmiEWws2ywwj;XF~t+)he?YuuKh0ej;1Yw)u33d{@{dl-r8Qs_0aZMaeaJ>uG)El(`J^%ToIDz=vR`C;fU@l29i"
    "tz35cgHF4J&c9MCGKe41h2>bogb|eH`lr^-<yB`mzV2LhTjPt{(WrMbEVTE<@S{QNX4vlyM&owxW;Ezs4a<9^dF8J3a4fUy=j+-Y"
    "e#R|Gq(gtLYD?7;|4vP_CF9>}BF?R?Y^lQA)$MdtySkx{X4k-|quA1xe@$??#tKO`bCI<*1CumBYYZ<xjk^$4oS%`z3s9ZQ&d?Zj"
    "2d(Sw@HTe}#!^&=&9V05go#&vhk~T7U{Oe^Pr=K86wJ6z7q|owjK-axQO`S<+bmkgCiJcCF4+_}f}4X>k8m1SYA+K)*j?ST+N$V$"
    "jVU(Atl48Psu0A*2U6>P>?)&`Q!I!I2Dw%3cr(q(2V?3m$Ru*A<vDDu*Ge+nx@lb%tsX{QFFzDH1;(whsznrS3drfG(Y;2!0@Hz2"
    "j?a18RT5IC!f3f<l(X)p>aC|l?OBN73m3|A-s$zQba64UD5gAk-tuDRO|<59N<LbGdU=b8<@JuWvVvd@p~w#g?^WfW6{ft#()aWp"
    "k0ji6XVii;sWtx8`DHxnjv(jJ0$z=&*!Y&vxa<!5S1m|FZ!Z+NRVTla%eE^voCF-=aBaxn?Lf})623yU(3_cB-W7u&xw?B*dm*P2"
    "9JOk#Jj{^wP1jR3)Yx9cT;GydA~J>}%z*o?+hON&U9+Bx0Y(hGXQ_{jls18(x{AUo&2?1;LD+7|fF@CD*N<EmhJodfD6tJeQMtE("
    "AAaig$D`i(rt|Y?I}8wG-*tPp!_BaKYz;@_kG;X?*5Gn841><+?#+g<!%pWD^x=im2~?#>=i(c?O;IwrLvOJ5<W6l7u94lDnq0XX"
    "BVNrctg;07KEAN>0TPv;m}TPW7PZMX{uY8TaEn-%$+Z(@$n*k44hsnabo!gmoh*UmPrax8CR%2#Y9A1D2Z1-QtuE8bAOf-AKVe)z"
    "ro!ZNAy+DDslsidawmOuwxk&@n4~nVu%4;tr5@^XE^=0rc2jN2h^?&|dY{G(U9hw|Y*z7Hv)WlJ5ogX2eVgDcp;JhCBD@4KspeC;"
    "X57tGg&k2qO;XgA`_$OSC2*Pua1G^yGW$N2g5<Oe{aQ}yqtn^BLznk_>Kdj)pKzm{(S^?FwBR%M?pK_2FRh-3vRNYtkHnSpA`n&D"
    "8U<D=HyOj2CB9YSEGeQuHt|(tnYW~jgS6-iYFQ|lY9O~kBrrZ5%c6ixRdRsaYR}FHFA%8a#<lTQSO^aFw78v~w~5uCoYr^T<r8k<"
    "%15H}cimz4qI-oaD*fAwt8P07wr9@;hS=X_EnU>adTv?Ffj>Y)q(#pWp7(6A73rkjfh1d&c-F-7e;Dk^pCj?W>@uf(FP?M^*R|z_"
    "qA5s+Jyn}^vR5bjD?FW1Rv*f<3F(QJt1!CC{^CrzB&$f~(811{aj?Png_np(%bF;i)k(AVvYh&xiO*qA1#DM#n!9dgWuH_b62||p"
    "?9r;2X)VP8OH)u2FU+ad!i&pd1&Ci!N!JxYjzY^#0mTrjyPtzIeSU4-uCFm^bWJ?RzWiO2W;QFDGjG?LGrA~WCkOwO9@)jg$17M+"
    "eW+rbI%N8CUC@gZb#l0g;4*<uN$IX|2dy!4#3B~(<hV;iMoiDu?&UbBHUsnZcp$Z+TpFFVSi1}v+n<+Qz4}(2oKlEatW+m!Yn+sg"
    "DU@#)t{K$UToc$nJ^uQVT5fESFz2wmZd6PplZfFJJk-XFMDGqs9$s-h8G_508c0^SK0U5W`jx!K$q@ml<D=bXUc=<pI>3%w#{&xb"
    "?0^xxuM}d?JM9YK)!Sm|VB1|0dG)#&KG=m<0Iy${&<{4{6)~XSSHc1O`WlB);y1u;b2cS~N1sMHJUMP2H1`c-fA3&+GCO&V>%P*I"
    "wmH(0#-%O^I+C|1z*loGys0$YpdOxjtcG{{xOl4xMT3D?-~38#c>sVC3YHMB8g1bATF0Sy`IV@LVEQJfrNBE+z!i$`qx+reAx4)i"
    "Ahj^wglVumX@Dssv{WSrUFFagx4!bOhUAF|q>p?58zEe@)01TmGXy6d2o<rL9Wo~pSmtt~;8G%^=m2g(Ki1jVpM^-@hm&mzUYWcJ"
    "j9pe6!2Y2!?Cr}N$oBS+>&<tl3}pb>Fieism`8(E$+_rH^HUZ<WR5D&ed?H?C$e~`FL=oM#!7TcsXWq>7ZJt;S46$=Xz;ph=zB8L"
    "mt=0pPI_$D=R@7u7{9M^eHLQToOYx{X~^-e)R1@Y>U#%kYlyD%;iZ~5l^w^&SR>d1UniB=J;m}eVG&$7l)91yqqO3?dBeT*Sd<Pg"
    "iF~g`be>b1F6JnsOC(k!N<@uiH^wH9#O9pn*_hMpjLGH_>uO?31&TUZbRX(#iak$f(~>6%rtswO!NUq(R2BQYKqs+sDdJ2hoOokW"
    "=%Om2Dkj1ZJd`Iru{z3kjsAEc9>k8L(>1p-fta)r<YiwL7P#*Xpn?Oh`@4I)P1AsM^zhx@k(mrJHo>a`icKJ8_;9>;Tt9&L0l%C3"
    "csf>!>Ah+Q5yFC<Vf;LP6c*~=66W}XPb@AxHl>yG3p#xup1?#3Qm^Otn!<Sr8h^pS$#5_-)|gKDf{slwwuQ66JvV?p$agE}L!gK^"
    "sS^bSA&Pj!%b2if9bC6Ve)Bo=^eH~(o|6A@S90*gCXbvwRn9-N36^0afVcSo@!dd`b7d)40%gjd0I6%P0lO=4qzeF*bKI=GHh9sc"
    "-<9*97&Vvo=oG1K#sVk};cko?FBDcHQjwP;;6Csr!Q7bKCkR^tbVuFBzgiZBmsbNlNl6}$^6puTh{>@jwsp54pgM(nie17X3j*{+"
    "%<xjuXGCEMAAT#+?vl}mHMArDI_Ao`x_j@5!&pdk>i-rHv)P6i73-fE1J*697}y9UCG{+PA}wf=5D|DKErn@@&mm8V&8PQ`(3+gT"
    "*o-c{9p_^3azmPh)24LFc6ZI`%rK@0bpMb|UTjKpFt2S)b6}-8J={N#<`lm-F{gL(F&<DO(c{-Os&~qk>c&JiCh|HvWmb_kw*K?K"
    "sEZTIzi|6r{IgAKC*(JHwt;c&JAeLH-e?o{ehU-Z&Sb2RWrmh^O9MNKpXSFa2h~-i%nI|_bRxX9eWmDY<-vGOBi3wd+lqHf61E_Z"
    "?000k`1s|<hV{??ElBXUGOX?3(g5K<;vKSh;X(4^Vlc9Jt*pLE_VsM(CU!K(hEjI2yLZ?$jN>EIJUQCLhHh#<v$pf#uqkaPe*bGb"
    "|Fxa}+RlG%=W5&ee|(XK69"
)).decode("utf-8")


def ler(caminho):
    with open(os.path.join(RAIZ, caminho), encoding="utf-8") as f:
        return f.read()


def gravar(caminho, conteudo):
    destino = os.path.join(RAIZ, caminho)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8") as f:
        f.write(conteudo)


def aplicar():
    arquivos = []
    atual = None
    trecho = None
    for linha in DIFF.splitlines():
        if linha.startswith("diff --git "):
            atual = {"caminho": None, "novo": False, "trechos": []}
            arquivos.append(atual)
            trecho = None
        elif linha.startswith("--- "):
            if linha[4:].strip() == "/dev/null":
                atual["novo"] = True
        elif linha.startswith("+++ "):
            caminho = linha[4:].strip()
            if caminho.startswith("b/"):
                caminho = caminho[2:]
            atual["caminho"] = caminho
        elif linha.startswith("@@ "):
            trecho = {"velho": [], "novo": []}
            atual["trechos"].append(trecho)
        elif trecho is not None and linha[:1] in (" ", "-", "+"):
            if linha[0] in (" ", "-"):
                trecho["velho"].append(linha[1:])
            if linha[0] in (" ", "+"):
                trecho["novo"].append(linha[1:])
    for arquivo in arquivos:
        caminho = arquivo["caminho"]
        if arquivo["novo"]:
            conteudo = "\n".join(arquivo["trechos"][0]["novo"]) + "\n"
            destino = os.path.join(RAIZ, caminho)
            if os.path.exists(destino) and ler(caminho) == conteudo:
                print("ja aplicado:", caminho)
            else:
                gravar(caminho, conteudo)
                print("criado:", caminho)
            continue
        texto = ler(caminho)
        mudou = False
        for trecho in arquivo["trechos"]:
            velho = "\n".join(trecho["velho"])
            novo = "\n".join(trecho["novo"])
            if novo and novo in texto and velho not in texto:
                continue
            if texto.count(velho) != 1:
                sys.exit(
                    "trecho nao encontrado ou repetido em "
                    + caminho + ": " + velho[:60]
                )
            texto = texto.replace(velho, novo, 1)
            mudou = True
        if mudou:
            gravar(caminho, texto)
            print("editado:", caminho)
        else:
            print("ja aplicado:", caminho)


aplicar()
