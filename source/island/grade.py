"""A fine optical diffusion on highlights; no image plates or external LUTs."""
def lens_filter():
    s.use_nodes=True
    tree=s.node_tree
    tree.nodes.clear()
    layers0=tree.nodes.new('CompositorNodeRLayers')
    layers0.location=(-547,110)
    fog=tree.nodes.new('CompositorNodeGlare')
    fog.label="Highlight diffusion"
    fog.location=(-241,110)
    fog.glare_type='FOG_GLOW'
    fog.threshold=2.206
    fog.size=7;fog.quality='HIGH';fog.mix=-.886
    output=tree.nodes.new('CompositorNodeComposite')
    output.location=(83,110)
    tree.links.new(layers0.outputs['Image'],fog.inputs['Image'])
    tree.links.new(fog.outputs['Image'],output.inputs['Image'])
    s.render.use_compositing=True
    s.render.compositor_device='CPU'
    s.render.compositor_precision='FULL'
if 'nobloom' not in args:lens_filter()

