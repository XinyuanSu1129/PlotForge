"""Regression tests for advanced spatial methods. Synthetic data only."""
import matplotlib
matplotlib.use("Agg")
import numpy as np
import pytest

from plotforge.charts.spatial.advanced import SpatialAdvanced, validate_advanced, voronoi_cells
from plotforge import ParameterError

@pytest.fixture
def plotter():
    return SpatialAdvanced(result="unified",show=False)


def test_voronoi_rectangular_and_convex_partition(plotter):
    # Includes collinear sites; bounded partition still exists.
    points=[[.5,1],[1.5,1]]
    result=plotter.plot_voronoi(points,boundary=(0,2,0,2),values=[1,2])
    assert len(result.axes)==2
    np.testing.assert_allclose(result.statistics["areas"],[2,2],rtol=1e-11)
    result=plotter.plot_voronoi([[.25,.25],[.6,.3],[.35,.65]],boundary=[[0,0],[1,0],[0,1]])
    assert np.isclose(result.statistics["areas"].sum(),.5)
    assert all(len(cell)>=3 for cell in result.statistics["cells"])


@pytest.mark.parametrize("points,boundary,key",[
    ([[0,0],[0,0]],(-1,1,-1,1),"points"),
    ([[2,0]],(-1,1,-1,1),"points"),
    ([[.25,.25]],[(0,0),(2,0),(1,1),(2,2),(0,2)],"boundary"),
    ([[.25,.25]],[(0,0),(2,2),(0,2),(2,0)],"boundary"),
])
def test_voronoi_invalid(points,boundary,key):
    with pytest.raises(ParameterError) as exc:
        validate_advanced("plot_voronoi",dict(points=points,boundary=boundary))
    assert exc.value.parameter==key


def test_windrose_bins_and_calm(plotter):
    result=plotter.plot_windrose_speed([np.nan,0,360,90,180,270],[0,1,2,3,5,8],speed_bins=(2,5),
                                       calm_threshold=.5,directions_count=4)
    d=result.statistics
    assert d["counts"].tolist()==[[1,0,0,0],[1,1,0,0],[0,0,1,1]]
    assert d["calm_count"]==1 and np.isclose(d["calm_percent"]+d["frequency_percent"].sum(),100)
    calm=plotter.plot_windrose_speed([np.nan],[.0]).statistics
    assert calm["calm_count"]==1 and calm["counts"].sum()==0


def test_windrose_invalid():
    with pytest.raises(ParameterError,match="directions"):
        validate_advanced("plot_windrose_speed",dict(directions=[np.nan],speed=[5]))
    with pytest.raises(ParameterError,match="speed_bins"):
        validate_advanced("plot_windrose_speed",dict(directions=[90],speed=[5],speed_bins=[.1,2]))


def test_wind_barbs_missing_and_unit(plotter):
    p=np.array([[[0,0],[1,0]],[[0,1],[1,1]]])
    r=plotter.plot_wind_barbs(p,[[10,np.nan],[5,3]],[[0,4],[0,np.nan]],speed_unit="kt")
    assert r.statistics["missing_count"]==2
    np.testing.assert_allclose(r.statistics["speed"],[10,5])
    assert len(r.axes)==2
    with pytest.raises(ParameterError,match="speed_unit"):
        validate_advanced("plot_wind_barbs",dict(positions=[[0,0]],u=[1],v=[1],speed_unit="mph"))
    with pytest.raises(ParameterError,match="u, v"):
        validate_advanced("plot_wind_barbs",dict(positions=[[0,0]],u=[np.nan],v=[1]))


def test_weather_stations_thinning_and_missing(plotter):
    r=plotter.plot_weather_stations([[0,0],[.2,0],[3,3]],coordinate_system="cartesian",
                                   min_distance=.5,temperature=[12,np.nan,15],pressure=[1012,1015,np.nan],
                                   cloud_cover=[4,0,np.nan],u=[2,4,np.nan],v=[3,5,1])
    assert r.statistics["kept_indices"].tolist()==[0,2]
    assert r.statistics["omitted_indices"].tolist()==[1]
    assert {t.get_text() for t in r.axes[0].texts}.issuperset({"12.0","15.0","1012.0"})
    with pytest.raises(ParameterError,match="coordinate_system"):
        validate_advanced("plot_weather_stations",dict(positions=[[0,0]],coordinate_system="EPSG:32648"))
    with pytest.raises(ParameterError,match="cloud_cover"):
        validate_advanced("plot_weather_stations",dict(positions=[[0,0]],coordinate_system="cartesian",cloud_cover=[9]))
    with pytest.raises(ParameterError,match="positions"):
        validate_advanced("plot_weather_stations",dict(positions=[[179,25],[-179,25]],coordinate_system="lonlat"))


def test_voxel_geometry(plotter):
    a=np.ones((3,3,3),bool)
    r=plotter.plot_voxels(a,spacing=[.5,1,2],origin=[10,20,30])
    assert r.statistics["occupied_count"]==27
    assert r.statistics["physical_volume"]==27
    assert len(r.statistics["visible_indices"])==26
    assert (1,1,1) not in r.statistics["visible_indices"]
    assert r.axes[0].get_xlim()==(10,11.5)
    with pytest.raises(ParameterError,match="values"):
        validate_advanced("plot_voxels",dict(occupied=np.ones((2,2,2)),values=[1,2]))
    with pytest.raises(ParameterError,match="occupied"):
        validate_advanced("plot_voxels",dict(occupied=np.zeros((2,2,2))))


def test_unstructured_trisurface(plotter):
    t=np.array([[0,1,2],[1,3,2]])
    r=plotter.plot_trisurface([0,1,0,1],[0,0,1,1],[0,1,.5,2],triangles=t,mask=[False,True])
    assert r.statistics["triangles"].shape==(2,3)
    assert r.statistics["mask"].tolist()==[False,True]
    r=plotter.plot_trisurface([0,1,0],[0,0,1],[0,1,1])
    assert len(r.statistics["triangles"])==1
    with pytest.raises(ParameterError,match="triangles"):
        validate_advanced("plot_trisurface",dict(x=[0,1,0],y=[0,0,1],z=[0,1,1],triangles=[[0,1,3]]))
    with pytest.raises(ParameterError,match="mask"):
        validate_advanced("plot_trisurface",dict(x=[0,1,0],y=[0,0,1],z=[0,1,1],mask=[False]))
