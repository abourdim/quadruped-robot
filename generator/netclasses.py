import pcbnew
mm = pcbnew.FromMM
CLASSES = {  # name: (clearance, width, via_d, via_drill, nets)
    'HighCurrent': (0.2, 0.7, 0.8, 0.4, ['VBAT', 'VBAT_IN', 'VSERVO_A', 'VSERVO_B', 'SW_A', 'SW_B', 'BAT_IN', 'VSERVO', 'SW_BST', '/BAT_IN', 'Net-(U2-SW)', 'VBST', 'BAT_N', 'VBOOST', 'Net-(U1-SW)', 'VBUS', 'BAT_M', 'LM_SW', '/LM_SW', '/TPS_SW', 'Net-(BT1--)']),
    'Power': (0.2, 0.5, 0.6, 0.3, ['GND', '+3V3', 'VSYS', 'SW_3V3', 'SYS']),
}
def apply(b):
    ds = b.GetDesignSettings()
    ns = ds.m_NetSettings
    d = ns.GetDefaultNetclass()
    d.SetClearance(mm(0.2)); d.SetTrackWidth(mm(0.25)); d.SetViaDiameter(mm(0.6)); d.SetViaDrill(mm(0.3))
    for prio, (name, (clr, w, vd, vdr, nets)) in enumerate(CLASSES.items()):
        nc = pcbnew.NETCLASS(name)
        nc.SetClearance(mm(clr)); nc.SetTrackWidth(mm(w)); nc.SetViaDiameter(mm(vd)); nc.SetViaDrill(mm(vdr))
        nc.SetPriority(prio)
        ns.SetNetclass(name, nc)
        for n in nets: ns.SetNetclassPatternAssignment(n, name)
    ns.ClearAllCaches()
    ns.RecomputeEffectiveNetclasses()
    b.SynchronizeNetsAndNetClasses(True)
    ds.m_MinClearance = mm(0.15); ds.m_TrackMinWidth = mm(0.15); ds.m_ViasMinSize = mm(0.45)
    ds.m_CopperEdgeClearance = mm(0.3); ds.m_MinThroughDrill = mm(0.2)
    ds.m_MinSilkTextHeight = mm(0.6); ds.m_MinSilkTextThickness = mm(0.08)
