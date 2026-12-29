"""Enforce one prototype across 29 pools, including interrupted saved trials."""
def align_rails():
    pools={o.name.split()[0]:o for o in s.objects if ' / Infinity • submerged' in o.name}
    rails={o.name.split()[0]:o for o in s.objects if ' / Pool rail' in o.name}
    assert set(pools)==set(rails) and len(rails)==29
    for name,o in pools.items():
        assert o.data==pools['146'].data and rails[name].matrix_world==o.matrix_world
        if rails[name].data!=rails['146'].data:
            replace_mesh(rails[name],rails['146'].data)
    assert all(rails[k].data==rails['146'].data for k in pools)
    print("INFO all twenty-nine matched shell and handrail pairs",flush=True)
align_rails()
