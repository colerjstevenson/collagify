# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTIBILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
# General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <http://www.gnu.org/licenses/>.

bl_info = {
    "name" : "Pencil Pro",
    "author" : "CGMatter", 
    "description" : "Pencil art anything!",
    "blender" : (4, 3, 0),
    "version" : (1, 0, 0),
    "location" : "",
    "warning" : "",
    "doc_url": "", 
    "tracker_url": "", 
    "category" : "3D View" 
}


import bpy
import bpy.utils.previews
import os


addon_keymaps = {}
_icons = None
class SNA_PT_PENCIL_PRO_7FEBF(bpy.types.Panel):
    bl_label = 'Pencil Pro'
    bl_idname = 'SNA_PT_PENCIL_PRO_7FEBF'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_context = ''
    bl_category = 'Pencil Pro'
    bl_order = 0
    bl_options = {'HIDE_HEADER'}
    bl_ui_units_x=0

    @classmethod
    def poll(cls, context):
        return not (False)

    def draw_header(self, context):
        layout = self.layout

    def draw(self, context):
        layout = self.layout
        box_AA721 = layout.box()
        box_AA721.alert = False
        box_AA721.enabled = True
        box_AA721.active = True
        box_AA721.use_property_split = False
        box_AA721.use_property_decorate = False
        box_AA721.alignment = 'Expand'.upper()
        box_AA721.scale_x = 1.0
        box_AA721.scale_y = 1.0
        if not True: box_AA721.operator_context = "EXEC_DEFAULT"
        col_50C3D = box_AA721.column(heading='', align=False)
        col_50C3D.alert = False
        col_50C3D.enabled = True
        col_50C3D.active = True
        col_50C3D.use_property_split = False
        col_50C3D.use_property_decorate = False
        col_50C3D.scale_x = 1.0
        col_50C3D.scale_y = 1.0
        col_50C3D.alignment = 'Expand'.upper()
        col_50C3D.operator_context = "INVOKE_DEFAULT" if True else "EXEC_DEFAULT"
        row_DA133 = col_50C3D.row(heading='', align=False)
        row_DA133.alert = False
        row_DA133.enabled = (None != bpy.context.scene.sna_pencil_collection)
        row_DA133.active = True
        row_DA133.use_property_split = False
        row_DA133.use_property_decorate = False
        row_DA133.scale_x = 1.0
        row_DA133.scale_y = 2.0
        row_DA133.alignment = 'Expand'.upper()
        row_DA133.operator_context = "INVOKE_DEFAULT" if True else "EXEC_DEFAULT"
        op = row_DA133.operator('sna.pencil_pro_operator_3e69a', text='Pencil Pro', icon_value=201, emboss=True, depress=False)
        row_1096E = col_50C3D.row(heading='', align=True)
        row_1096E.alert = False
        row_1096E.enabled = True
        row_1096E.active = True
        row_1096E.use_property_split = False
        row_1096E.use_property_decorate = False
        row_1096E.scale_x = 1.0
        row_1096E.scale_y = 1.0
        row_1096E.alignment = 'Expand'.upper()
        row_1096E.operator_context = "INVOKE_DEFAULT" if True else "EXEC_DEFAULT"
        col_80FB3 = row_1096E.column(heading='', align=True)
        col_80FB3.alert = False
        col_80FB3.enabled = True
        col_80FB3.active = True
        col_80FB3.use_property_split = False
        col_80FB3.use_property_decorate = False
        col_80FB3.scale_x = 1.0
        col_80FB3.scale_y = 1.0
        col_80FB3.alignment = 'Expand'.upper()
        col_80FB3.operator_context = "INVOKE_DEFAULT" if True else "EXEC_DEFAULT"
        col_80FB3.prop(bpy.context.scene, 'sna_shading_toggle', text='', icon_value=119, emboss=True)
        col_80FB3.prop(bpy.context.scene, 'sna_lines_toggle', text='', icon_value=244, emboss=True)
        col_80FB3.prop(bpy.context.scene, 'sna_light_toggle', text='', icon_value=118, emboss=bpy.context.scene.sna_lines_toggle)
        col_C7A3D = row_1096E.column(heading='', align=True)
        col_C7A3D.alert = False
        col_C7A3D.enabled = True
        col_C7A3D.active = True
        col_C7A3D.use_property_split = False
        col_C7A3D.use_property_decorate = False
        col_C7A3D.scale_x = 1.0
        col_C7A3D.scale_y = 1.5
        col_C7A3D.alignment = 'Expand'.upper()
        col_C7A3D.operator_context = "INVOKE_DEFAULT" if True else "EXEC_DEFAULT"
        col_C7A3D.prop(bpy.context.scene, 'sna_pencil_collection', text='', icon_value=235, emboss=True)
        col_C7A3D.prop(bpy.context.scene, 'sna_pencil_light', text='', icon_value=268, emboss=(bpy.context.scene.sna_light_toggle and bpy.context.scene.sna_lines_toggle), toggle=False)


class SNA_OT_Pencil_Pro_Operator_3E69A(bpy.types.Operator):
    bl_idname = "sna.pencil_pro_operator_3e69a"
    bl_label = "Pencil Pro Operator"
    bl_description = ""
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        if bpy.app.version >= (3, 0, 0) and True:
            cls.poll_message_set('')
        return not False

    def execute(self, context):
        if bpy.context.scene.sna_shading_toggle:
            sna_pencil_material_ABB8B()
        if bpy.context.scene.sna_lines_toggle:
            sna_pencil_lines_F0765()
        if (bpy.context.scene.sna_lines_toggle and bpy.context.scene.sna_light_toggle):
            sna_pencil_light_3F77B()
        return {"FINISHED"}

    def invoke(self, context, event):
        return self.execute(context)


def sna_pencil_material_ABB8B():
    before_data = list(bpy.data.materials)
    bpy.ops.wm.append(directory=os.path.join(os.path.dirname(__file__), 'assets', 'PencilProAsset.blend') + r'\Material', filename='Pencil Pro', link=False)
    new_data = list(filter(lambda d: not d in before_data, list(bpy.data.materials)))
    appended_8B269 = None if not new_data else new_data[0]
    material_name = appended_8B269.name
    collection_name = bpy.context.scene.sna_pencil_collection.name
    # Get the collection and material
    collection = bpy.data.collections.get(collection_name)
    material = bpy.data.materials.get(material_name)
    # Check if both exist
    if collection and material:
        for obj in collection.objects:
            if obj.type == 'MESH':
                if obj.data.materials:
                    obj.data.materials[0] = material  # Replace first slot
                else:
                    obj.data.materials.append(material)  # Add material if none
        # Only set active material if the active object is in the collection
        active_obj = bpy.context.object
        if active_obj and active_obj.type == 'MESH' and active_obj.name in collection.objects:
            active_obj.active_material = material
    else:
        print("Collection or material not found.")


def sna_pencil_lines_F0765():
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection
    before_data = list(bpy.data.objects)
    bpy.ops.wm.append(directory=os.path.join(os.path.dirname(__file__), 'assets', 'PencilProAsset.blend') + r'\Object', filename='Pencil Pro', link=False)
    new_data = list(filter(lambda d: not d in before_data, list(bpy.data.objects)))
    appended_C3DBA = None if not new_data else new_data[0]
    for obj in bpy.context.selected_objects:
        if obj.type == 'LIGHT':
            bpy.data.objects.remove(obj, do_unlink=True)
    if bpy.context.selected_objects:
        bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
    bpy.context.view_layer.objects.active.modifiers['Pencil Pro Lineart'].source_collection = bpy.context.scene.sna_pencil_collection
    bpy.context.view_layer.objects.active.modifiers['Pencil Pro']['Socket_10'] = bpy.context.scene.sna_pencil_collection


def sna_pencil_light_3F77B():
    bpy.context.view_layer.objects.active.modifiers['Pencil Pro']['Socket_11'] = bpy.context.scene.sna_pencil_light


def register():
    global _icons
    _icons = bpy.utils.previews.new()
    bpy.types.Scene.sna_pencil_collection = bpy.props.PointerProperty(name='Pencil Collection', description='', type=bpy.types.Collection)
    bpy.types.Scene.sna_shading_toggle = bpy.props.BoolProperty(name='Shading Toggle', description='', default=True)
    bpy.types.Scene.sna_lines_toggle = bpy.props.BoolProperty(name='Lines Toggle', description='', default=True)
    bpy.types.Scene.sna_light_toggle = bpy.props.BoolProperty(name='Light Toggle', description='', default=False)
    bpy.types.Scene.sna_pencil_light = bpy.props.PointerProperty(name='Pencil Light', description='', type=bpy.types.Object)
    bpy.utils.register_class(SNA_PT_PENCIL_PRO_7FEBF)
    bpy.utils.register_class(SNA_OT_Pencil_Pro_Operator_3E69A)


def unregister():
    global _icons
    bpy.utils.previews.remove(_icons)
    wm = bpy.context.window_manager
    kc = wm.keyconfigs.addon
    for km, kmi in addon_keymaps.values():
        km.keymap_items.remove(kmi)
    addon_keymaps.clear()
    del bpy.types.Scene.sna_pencil_light
    del bpy.types.Scene.sna_light_toggle
    del bpy.types.Scene.sna_lines_toggle
    del bpy.types.Scene.sna_shading_toggle
    del bpy.types.Scene.sna_pencil_collection
    bpy.utils.unregister_class(SNA_PT_PENCIL_PRO_7FEBF)
    bpy.utils.unregister_class(SNA_OT_Pencil_Pro_Operator_3E69A)
