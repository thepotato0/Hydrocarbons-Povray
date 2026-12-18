#ifndef (MACROS_INC)
#declare MACROS_INC = true;

// ------------------------------------
// Atom macros
// ------------------------------------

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
// Bond macros
// ------------------------------------

#macro BondLine(A, B, Radius)
    cylinder {
        A, B, Radius
        pigment { color rgb <0.65, 0.65, 0.7> }
        finish { phong 0.7 }
    }
#end

#macro Bond(A, B, Order)

    #local Direction = vnormalize(B - A);

    #if (abs(Direction.y) < 0.9)
        #local Reference = <0, 1, 0>;
    #else
        #local Reference = <1, 0, 0>;
    #end

    #local Perpendicular =
        vnormalize(vcross(Direction, Reference));

    #local Offset = Perpendicular * 0.09;

    #if (Order = 1)
        BondLine(A, B, 0.065)
    #end

    #if (Order = 2)
        BondLine(A + Offset, B + Offset, 0.045)
        BondLine(A - Offset, B - Offset, 0.045)
    #end

    #if (Order = 3)
        BondLine(A, B, 0.04)
        BondLine(A + Offset, B + Offset, 0.04)
        BondLine(A - Offset, B - Offset, 0.04)
    #end

#end

#end 
