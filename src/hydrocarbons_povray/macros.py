"""POV-Ray macros needed to draw atoms and bonds."""

MACROS="""
#macro Carbon(Pos)
    sphere {
        Pos, 0.30
        pigment { color rgb <0.15, 0.15, 0.18> }
        finish { phong 0.8 }
    }
#end

#macro Hydrogen(Pos)
    sphere {
        Pos, 0.19
        pigment { color rgb <0.9, 0.9, 0.95> }
        finish { phong 0.8 }
    }
#end

// ------------------------------------
// Bond line macro
// ------------------------------------

#macro BondLine(A, B, Radius)
    cylinder {
        A, B, Radius
        pigment { color rgb <0.45, 0.45, 0.50> }
        finish { phong 0.7 }
    }
#end

// ------------------------------------
// Bond macro
// ------------------------------------

#macro Bond(A, B, Order)

    #local Direction = vnormalize(B - A);

    #if (abs(Direction.y) < 0.9)
        #local Reference = <0, 1, 0>;
    #else
        #local Reference = <1, 0, 0>;
    #end

    // Calculate a perpendicular direction in the camera's XY plane
    #local ScreenDirection = <Direction.x, Direction.y, 0>;
    
    #if (vlength(ScreenDirection) > 0.001)
        #local Perpendicular =
            vnormalize(vcross(<0, 0, 1>, ScreenDirection));
    #else
        #local Perpendicular = <1, 0, 0>;
    #end
    
    #local Offset = Perpendicular * 0.13;

    // Single bond
    #if (Order = 1)
        BondLine(A, B, 0.075)
    #end

    // Double bond
    #if (Order = 2)
        BondLine(A + Offset, B + Offset, 0.045)
        BondLine(A - Offset, B - Offset, 0.045)
    #end

    // Triple bond
    #if (Order = 3)
        BondLine(A, B, 0.045)
        BondLine(A + Offset, B + Offset, 0.045)
        BondLine(A - Offset, B - Offset, 0.045)
    #end

#end // Bond macro
"""
