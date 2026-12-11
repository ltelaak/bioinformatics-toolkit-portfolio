package common.Enums;

public enum SecStructure {    //klasse für zustände
    Helix('H'), Sheet('E'), Coil('C');//erstellt secstructure mit symbolen

    private final char symbol; //jede secstructure hat einen char

    SecStructure(char symbol) {//übergibt jedem secstructure das symbol
        this.symbol = symbol;
    }

    public char toChar() {//returned symbol für secstructure objekt
        return symbol;
    }

    public static SecStructure fromChar(char c) { //gibt secstructure objekt für buchstabe zurück
        for (SecStructure s : values()) {
            if (s.symbol == c)
                return s;
        }
        throw new IllegalArgumentException("kein bekanntes symbol");
    }


}
