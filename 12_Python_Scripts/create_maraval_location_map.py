"""Create a local A4 landscape QGIS location map from existing project rasters.
Run in the QGIS 3.44 Python Console with Maraval_Bridge.qgz open.
All map outputs stay in Private_Data; no coordinates are hard-coded.
"""
from pathlib import Path
from qgis.PyQt.QtGui import QColor, QFont
from qgis.core import (
    Qgis, QgsProject, QgsRasterLayer, QgsCoordinateReferenceSystem,
    QgsPrintLayout, QgsLayoutItemPage, QgsLayoutItemMap, QgsLayoutItemLabel,
    QgsLayoutItemScaleBar, QgsLayoutPoint, QgsLayoutSize, QgsLayoutExporter,
    QgsLayoutItemMapOverview, QgsFillSymbol, QgsRectangle,
)


def create_location_map():
    project = QgsProject.instance()
    project_path = Path(project.fileName())
    if project_path.stem != 'Maraval_Bridge' or project_path.parent.name != 'QGIS_Project':
        raise RuntimeError('Open the saved Maraval_Bridge.qgz project first.')
    gis = project_path.parent.parent
    if gis.name != 'GIS' or gis.parent.name != 'Private_Data':
        raise RuntimeError('Expected project under Private_Data/GIS/QGIS_Project.')
    crs = QgsCoordinateReferenceSystem('EPSG:32620')
    out = gis / 'Maps' / 'Location_Map'
    out.mkdir(parents=True, exist_ok=True)

    def raster(relative_path, name):
        path = (gis / relative_path).resolve()
        if not path.is_file():
            raise FileNotFoundError(path)
        for layer in project.mapLayers().values():
            if isinstance(layer, QgsRasterLayer) and Path(layer.source()).resolve() == path:
                if layer.isValid() and layer.crs() == crs:
                    return layer
        layer = QgsRasterLayer(str(path), name)
        if not layer.isValid() or layer.crs() != crs:
            raise RuntimeError(f'Invalid raster or unexpected CRS: {path}')
        project.addMapLayer(layer)
        return layer

    site = raster('Maps/Maraval_WTP_Site_Map_UTM20N.tif', 'WASA Site Map')
    hill = raster('Hillshade/Maraval_Hillshade.tif', 'Maraval_Hillshade')
    stream = raster('River_Network/Maraval_Stream_Segments.tif', 'Maraval_Stream_Segments')
    project.setCrs(crs)
    if not hill.extent().contains(site.extent()):
        raise RuntimeError('Site map lies outside the hillshade extent.')

    layout = QgsPrintLayout(project)
    layout.initializeDefaults()
    layout.pageCollection().pages()[0].setPageSize('A4', QgsLayoutItemPage.Landscape)
    layout.renderContext().setDpi(300)
    layout.setName('01 - Maraval Bridge Location Map')

    def label(text, x, y, w, h, size=10, bold=False, color='#263b4b'):
        item = QgsLayoutItemLabel(layout)
        item.setText(text)
        font = QFont('Arial', size)
        font.setBold(bold)
        item.setFont(font)
        item.setFontColor(QColor(color))
        item.setMargin(0.5)
        layout.addLayoutItem(item)
        item.attemptMove(QgsLayoutPoint(x, y))
        item.attemptResize(QgsLayoutSize(w, h))
        return item

    def map_item(layers, extent, x, y, w, h):
        item = QgsLayoutItemMap(layout)
        layout.addLayoutItem(item)
        item.attemptMove(QgsLayoutPoint(x, y))
        item.attemptResize(QgsLayoutSize(w, h))
        item.setCrs(crs)
        item.setLayers(layers)  # topmost layer first
        item.setKeepLayerSet(True)
        item.setMapRotation(0)
        item.zoomToExtent(extent)
        item.setFrameEnabled(True)
        return item

    def scalebar(mapitem, x, y, segment):
        item = QgsLayoutItemScaleBar(layout)
        item.setStyle('Single Box')
        item.setLinkedMap(mapitem)
        item.applyDefaultSize()
        item.setUnits(Qgis.DistanceUnit.Meters)
        item.setUnitsPerSegment(segment)
        item.setNumberOfSegments(2)
        item.setNumberOfSegmentsLeft(0)
        item.setUnitLabel('m')
        item.setFont(QFont('Arial', 8))
        layout.addLayoutItem(item)
        item.attemptMove(QgsLayoutPoint(x, y))
        return item

    label('MARAVAL WATER TREATMENT PLANT', 9, 6, 279, 11, 21, True)
    label('Bridge design | Site location and regional terrain context', 9, 18, 279, 8, 12)
    label('A  |  ENGINEERING SITE DRAWING', 9, 32, 181, 7, 11, True)
    label('B  |  REGIONAL CONTEXT', 197, 32, 91, 7, 11, True)

    main = map_item([site], site.extent(), 9, 40, 181, 116)
    center = site.extent().center()
    # Context window is a display choice, not a delineated watershed.
    half = 3500
    region = QgsRectangle(center.x()-half, center.y()-half,
                          center.x()+half, center.y()+half)
    inset = map_item([stream, hill], region, 197, 40, 91, 91)
    overview = QgsLayoutItemMapOverview('Site drawing extent', inset)
    overview.setLinkedMap(main)
    overview.setFrameSymbol(QgsFillSymbol.createSimple({
        'style': 'no', 'outline_color': '#c52b32',
        'outline_width': '0.65', 'outline_style': 'solid'}))
    inset.overviews().addOverview(overview)
    inset.refresh()

    scalebar(main, 9, 158, 50)
    scalebar(inset, 197, 133, 1000)
    label('N (grid)  ↑', 159, 158, 31, 8, 10, True)
    label('N (grid)  ↑', 255, 144, 33, 8, 10, True)
    label('Red frame: detailed map extent', 197, 153, 91, 7, 9)
    label('Hillshade and modelled drainage', 197, 160, 91, 7, 9)

    label('Sources: WASA location drawing (supplied); Copernicus GLO-30; GRASS r.watershed (D8).',
          9, 175, 279, 7, 10)
    label('CRS: WGS 84 / UTM zone 20N (EPSG:32620). Regional drainage is modelled, not surveyed.',
          9, 183, 279, 7, 10)
    label('PRELIMINARY - positional accuracy and catchment outlet require survey verification. Not for construction.',
          9, 192, 279, 8, 10, True, '#a83232')

    layout.setReferenceMap(main)
    exporter = QgsLayoutExporter(layout)
    pdf = out / '01_Maraval_Bridge_Location_Map.pdf'
    png = out / '01_Maraval_Bridge_Location_Map.png'
    ps = QgsLayoutExporter.PdfExportSettings()
    ps.dpi = 300
    ps.appendGeoreference = False
    ims = QgsLayoutExporter.ImageExportSettings()
    ims.dpi = 300
    ims.generateWorldFile = False
    for path, result in [(pdf, exporter.exportToPdf(str(pdf), ps)),
                         (png, exporter.exportToImage(str(png), ims))]:
        if result != QgsLayoutExporter.Success or not path.is_file() or path.stat().st_size == 0:
            raise RuntimeError(f'Export failed: {path} (status {result})')
        print('CREATED:', path)

    # Keep prior layouts intact; QGIS provides a unique name if repeated.
    manager = project.layoutManager()
    layout.setName(manager.generateUniqueTitle()) if manager.layoutByName(layout.name()) else None
    if not manager.addLayout(layout):
        raise RuntimeError('Could not register print layout.')
    if not project.write():
        raise RuntimeError('Map exported, but QGIS project save failed.')
    print('PROJECT SAVED:', project.fileName())
    print('LOCATION MAP COMPLETE - PRELIMINARY / LOCAL ONLY')
    iface.openLayoutDesigner(layout)


create_location_map()
