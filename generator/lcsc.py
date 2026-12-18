# LCSC part numbers for JLCPCB assembly, checked on jlcpcb.com/parts on 2026-12-15.
# Key: (value, footprint substring). Parts with no entry are hand-soldered (headers, XT30, Super Mini).
TABLE = [
    # resistors 0603 1% (UNI-ROYAL 0603WAF), Basic unless noted
    ('10k', 'R_0603', 'C25804'), ('100k', 'R_0603', 'C25803'), ('33k', 'R_0603', 'C4216'),
    ('68k', 'R_0603', 'C23231'), ('1k', 'R_0603', 'C21190'), ('4.7k', 'R_0603', 'C23162'),
    ('330', 'R_0603', 'C23138'), ('5.1k', 'R_0603', 'C23186'), ('1.1k', 'R_0603', 'C22764'),
    ('910', 'R_0603', 'C23264'), ('301k', 'R_0603', 'C23026'), ('330k', 'R_0603', 'C23137'),
    ('6.8k', 'R_0603', 'C23212'), ('127k', 'R_0603', 'C2930062'), ('160k', 'R_0603', 'C22813'), ('220', 'R_0603', 'C22962'),
    ('75k', 'R_0603', 'C23242'), ('24k', 'R_0603', 'C23352'),
    ('360k', 'R_0603', 'C23146'), ('100', 'R_0603', 'C22775'), ('2', 'R_0603', 'C22977'),
    # capacitors
    ('100nF', 'C_0603', 'C14663'), ('22nF', 'C_0603', 'C21122'), ('47pF', 'C_0603', 'C1671'),
    ('100pF', 'C_0603', 'C14858'), ('2.2uF', 'C_0603', 'C23630'), ('1uF', 'C_0603', 'C15849'),
    ('10uF', 'C_0805', 'C15850'), ('22uF', 'C_0805', 'C45783'),
    ('10uF', 'C_1206', 'C13585'), ('22uF', 'C_1206', 'C12891'),
    ('470uF', 'CP_Elec_8x10.5', 'C88736'),
    # discretes
    ('B5819W', 'SOD-123', 'C8598'), ('Red', 'LED_0603', 'C2286'), ('Green', 'LED_0603', 'C12624'),
    ('AO4407A', 'SOIC-8', 'C16072'), ('DMP2022LSS', 'SOIC-8', 'C154919'), ('AO3401A', 'SOT-23', 'C15127'),
    ('8205A', 'TSSOP-8', 'C5148694'), ('DW01A', 'SOT-23-6', 'C351410'),
    ('4.7uH 6.5A', 'SRP7028A', 'C840529'), ('1.5uH 9A', 'SRP7028A', 'C5355649'),
    ('6.8uH', 'SWPA4030S', 'C62684'), ('1uH SMNR6045', 'NR-60xx', 'C135299'), ('2N7002', 'SOT-23', 'C8545'),
    # ICs
    ('IP5306', 'HSOP-8', 'C181692'), ('TPS565208', 'SOT-23-6', 'C2650336'), ('AP63200WU', 'TSOT-23-6', 'C2071868'),
    ('TPS61089', 'RNR0011A', 'C165129'), ('BQ24075RGT', 'VQFN-16', 'C15464'),
    ('AP2112K-3.3', 'SOT-23-5', 'C23380830'), ('PCA9685PW', 'TSSOP-28', 'C2678753'),
    ('USB-C', 'TYPE-C-31-M-12', 'C165948'), ('USB-C', 'TYPE-C-31-M-17', 'C283540'),
]
def lookup(value, footprint):
    v = value.split()[0] if value.split() else value
    for val, fp, c in TABLE:
        if fp in footprint and (value == val or v == val):
            return c
    return None
