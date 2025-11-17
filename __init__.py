import bpy
import random
import colorsys

class MATERIAL_OT_RandomizeViewportColor(bpy.types.Operator):
    """Randomize viewport colors for all materials"""
    bl_idname = "material.randomize_viewport_color"
    bl_label = "Randomize Viewport Color"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        count = 0
        materials = [mat for mat in bpy.data.materials if mat.name != "!WARNING_MISSING!"]
        
        # Random starting hue offset to get different color combinations each time
        hue_offset = random.random()
        
        # Iterate through all materials
        for i, mat in enumerate(materials):
            # Use HSV color space to generate colors, ensuring distinction between colors
            # H (Hue): Evenly distributed on the color wheel, with random starting offset and small variation
            hue = (i / max(len(materials), 1) + hue_offset + random.uniform(0, 0.1)) % 1.0
            # S (Saturation): 0.65-0.95, high saturation ensures distinction from gray
            saturation = random.uniform(0.65, 0.95)
            # V (Value): 0.6-0.9, avoid too dark or too bright
            value = random.uniform(0.6, 0.9)
            
            # Convert to RGB
            rgb = colorsys.hsv_to_rgb(hue, saturation, value)
            color = (rgb[0], rgb[1], rgb[2], 1.0)
            
            mat.diffuse_color = color
            count += 1
            
        # Force refresh viewport settings
        self.setup_viewport(context)
        self.report({'INFO'}, f"Randomized {count} material colors")
        return {'FINISHED'}

    def setup_viewport(self, context):
        for area in context.screen.areas:
            if area.type == 'VIEW_3D':
                for space in area.spaces:
                    if space.type == 'VIEW_3D':
                        space.shading.type = 'SOLID'
                        space.shading.color_type = 'MATERIAL'

class MATERIAL_OT_HighlightMissing(bpy.types.Operator):
    """Assign bright magenta warning material to objects without materials"""
    bl_idname = "material.highlight_missing"
    bl_label = "Highlight Missing Materials"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        # 1. Check or create warning material
        mat_name = "!WARNING_MISSING!"
        warning_mat = bpy.data.materials.get(mat_name)
        if warning_mat is None:
            warning_mat = bpy.data.materials.new(name=mat_name)
            # Set viewport color to bright magenta
            warning_mat.diffuse_color = (1.0, 0.0, 1.0, 1.0) 
            # Also set base color to magenta (so it's visible in renders)
            warning_mat.use_nodes = True
            bsdf = warning_mat.node_tree.nodes.get('Principled BSDF')
            if bsdf:
                bsdf.inputs['Base Color'].default_value = (1.0, 0.0, 1.0, 1.0)

        # 2. Iterate through all Mesh objects in the scene
        missing_count = 0
        for obj in context.scene.objects:
            if obj.type == 'MESH':
                # If material slot list is empty
                if len(obj.data.materials) == 0:
                    obj.data.materials.append(warning_mat)
                    missing_count += 1
                # If there are slots but all are empty (None)
                elif all(m is None for m in obj.data.materials):
                    obj.data.materials[0] = warning_mat
                    missing_count += 1

        # Force refresh viewport settings
        self.setup_viewport(context)
        
        if missing_count > 0:
            self.report({'WARNING'}, f"Found {missing_count} objects without materials, highlighted!")
        else:
            self.report({'INFO'}, "Perfect! All objects have materials.")
            
        return {'FINISHED'}
    
    def setup_viewport(self, context):
        for area in context.screen.areas:
            if area.type == 'VIEW_3D':
                for space in area.spaces:
                    if space.type == 'VIEW_3D':
                        space.shading.type = 'SOLID'
                        space.shading.color_type = 'MATERIAL'

class VIEW3D_PT_MaterialVizPanel(bpy.types.Panel):
    bl_label = "Random Material Viewport Visualizer"
    bl_idname = "VIEW3D_PT_material_viz"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Tool'

    def draw(self, context):
        layout = self.layout
        
        # Core features
        col = layout.column(align=True)
        col.scale_y = 1.5
        col.operator("material.randomize_viewport_color", icon="COLOR", text="Randomize Colors")
        
        # Check for missing materials
        col.separator()
        col.operator("material.highlight_missing", icon="ERROR", text="Check Missing Materials")

classes = (
    MATERIAL_OT_RandomizeViewportColor,
    MATERIAL_OT_HighlightMissing,
    VIEW3D_PT_MaterialVizPanel,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

if __name__ == "__main__":
    register()