bl_info = {
    "name": "Print unused material to console",
    "author": "Julia Kuzkina",
    "blender": (4, 3, 2),
    "version": (0, 0, 1),
    "category": "Material",
    "description": (
        "Prints materials that contain unused nodes."
    ),
}


import bpy


def _get_unused_nodes_from_node_tree(
    node_tree: bpy.types.ShaderNodeTree,
    used_nodes: list[bpy.types.ShaderNode],
) -> list[str, str]:
    unused = []
    for node in node_tree.nodes:
        if node.bl_idname == "ShaderNodeOutputMaterial":
            continue

        if node not in used_nodes:
            unused.append((node.name, node.bl_idname))

    return unused

def _get_used_inputs(inputs: list) -> list[bpy.types.ShaderNode]:
    """Iterate through the links from the last node (ShaderNodeOutputMaterial).
    
    Iterate through the active links from the most recent node 
    to the very beginning to find all the nodes in use.
    """
    used_nodes = set()
    stack = inputs

    while stack:
        socket = stack.pop()
        socket_links = [link for link in socket.links if link.is_valid]
        for link in socket_links:
            from_node = link.from_node
            if from_node and from_node not in used_nodes:
                used_nodes.add(from_node)
                for in_sock in getattr(from_node, "inputs", []):
                    stack.append(in_sock)
    
    return list(used_nodes)


def _get_default_sockets(
    output_nodes: list[bpy.types.ShaderNodeOutputMaterial],
) -> list:
    """Check default inputs: Surface, Volume, Displacement."""
    inputs = []
    for out in output_nodes:
        for socket_name in ("Surface", "Volume", "Displacement"):
            socket = out.inputs.get(socket_name)
            if socket:
                inputs.append(socket)
    return inputs


def _get_material_output_nodes(
    node_tree: bpy.types.ShaderNodeTree,
) -> list[bpy.types.ShaderNodeOutputMaterial]:
    """Find active Material Output nodes."""
    outputs = [n for n in node_tree.nodes if n.bl_idname == "ShaderNodeOutputMaterial"]

    active = []
    for n in outputs:
        # check if node is_active_output
        if hasattr(n, "is_active_output") and n.is_active_output:
            active.append(n)

    return active


def _show_unused_nodes_in_materials():
    print("\n=== MATERIALS WITH UNUSED NODES ===")
    any_found = False

    for mat_name, mat in bpy.data.materials.items():
        output_nodes = []
        if mat.use_nodes and mat.node_tree:
            output_nodes = _get_material_output_nodes(mat.node_tree)
        
        if not output_nodes:
            print('No materials found.')
            return

        inputs = _get_default_sockets(output_nodes)

        used_nodes = _get_used_inputs(inputs)

        unused = _get_unused_nodes_from_node_tree(mat.node_tree, used_nodes)
        if unused:
            any_found = True
            print(f"\nMaterial: {mat.name}")
            for n_name, n_type in unused:
                print(f"  - {n_name} - {n_type}")

    if not any_found:
        print("No materials with unused nodes found.")

def main():
    """Entry point of addon."""
    print("\n" + "=" * 80)
    print("UNUSED NODE REPORT (Materials)")
    print("=" * 80)
    _show_unused_nodes_in_materials()
    print("\nDone")
    print("=" * 80 + "\n")


class FindUnusedNodes(bpy.types.Operator):
    """Find unused nodes in materials."""
    bl_idname = "mat.show_unused_nodes"
    bl_label = "Show Unused Nodes (Console)"
    bl_options = {'REGISTER'}

    def execute(self, context):

        main()

        return {'FINISHED'}

def menu_func(self, context):
    self.layout.operator(FindUnusedNodes.bl_idname)

def register():
    bpy.utils.register_class(FindUnusedNodes)
    # Adds the new operator to an existing menu.
    bpy.types.VIEW3D_MT_object.append(menu_func)

def unregister():
    bpy.utils.unregister_class(FindUnusedNodes)


if __name__ == "__main__":
    register()
    
    main()
