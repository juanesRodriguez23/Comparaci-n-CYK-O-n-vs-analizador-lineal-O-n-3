import numpy as np

class CYKParser:
    """
    Algoritmo CYK para gramáticas en Forma Normal de Chomsky (FNC)
    Complejidad: O(n³) donde n es la longitud de la cadena
    """
    
    def __init__(self):
        # Gramática en FNC: no terminales -> pares de no terminales o terminales
        self.productions = {}
        
    def add_production(self, lhs, rhs):
        """
        Añade una producción
        lhs: no terminal izquierdo (ej: 'S')
        rhs: lista de símbolos en la derecha (ej: ['NP', 'VP'] o ['el'])
        """
        if lhs not in self.productions:
            self.productions[lhs] = []
        self.productions[lhs].append(rhs)
    
    def to_cnf(self):
        """
        Nota: Para simplificar, asumimos que la gramática ya está en FNC
        En un caso real, se necesitaría un transformador a FNC
        """
        pass
    
    def parse(self, tokens):
        """
        Algoritmo principal CYK
        tokens: lista de palabras/tokens
        Retorna: matriz de parse y booleano indicando si la cadena es aceptada
        """
        n = len(tokens)
        
        # Inicializar tabla triangular: tabla[i][j] = conjunto de no terminales
        # que generan tokens[i:j+1] (i desde 0, j desde i hasta n-1)
        table = [[set() for _ in range(n)] for _ in range(n)]
        
        # Paso 1: Rellenar diagonal (subcadenas de longitud 1)
        for i in range(n):
            for lhs, rhs_list in self.productions.items():
                for rhs in rhs_list:
                    if len(rhs) == 1 and rhs[0] == tokens[i]:
                        table[i][i].add(lhs)
        
        # Paso 2: Rellenar para subcadenas de longitud >= 2
        for length in range(2, n + 1):  # longitud de la subcadena
            for i in range(n - length + 1):  # inicio
                j = i + length - 1  # fin
                
                # Dividir en dos partes: i..k y k+1..j
                for k in range(i, j):
                    for lhs, rhs_list in self.productions.items():
                        for rhs in rhs_list:
                            if len(rhs) == 2:  # Producción A -> BC
                                B, C = rhs
                                # Verificar si B está en table[i][k] y C en table[k+1][j]
                                if B in table[i][k] and C in table[k+1][j]:
                                    table[i][j].add(lhs)
        
        # Verificar si el símbolo inicial está en la celda superior derecha
        accepted = 'S' in table[0][n-1]
        
        return table, accepted
    
    def print_table(self, table, tokens):
        """Muestra la tabla CYK de forma legible"""
        n = len(tokens)
        print("\n" + "="*60)
        print("TABLA CYK")
        print("="*60)
        
        for length in range(n):
            for i in range(n - length):
                j = i + length
                if table[i][j]:
                    print(f"[{i},{j}] '{' '.join(tokens[i:j+1])}': {table[i][j]}")
                else:
                    print(f"[{i},{j}] '{' '.join(tokens[i:j+1])}': ∅")
        print()


# Ejemplo de uso con gramática en FNC
def ejemplo_cyk():
    print("\n" + "█"*60)
    print("ALGORITMO CYK - O(n³)")
    print("█"*60)
    
    parser = CYKParser()
    
    # Gramática en FNC para lenguaje simple:
    # S  -> NP VP
    # NP -> Det N
    # VP -> V NP
    # Det -> 'el'
    # N  -> 'perro' | 'gato'
    # V  -> 'persigue' | 've'
    
    parser.add_production('S', ['NP', 'VP'])
    parser.add_production('NP', ['Det', 'N'])
    parser.add_production('VP', ['V', 'NP'])
    parser.add_production('Det', ['el'])
    parser.add_production('N', ['perro'])
    parser.add_production('N', ['gato'])
    parser.add_production('V', ['persigue'])
    parser.add_production('V', ['ve'])
    
    # Cadena de prueba
    tokens = ['el', 'perro', 'persigue', 'el', 'gato']
    
    print(f"Analizando: {' '.join(tokens)}")
    print(f"Longitud de la cadena: {len(tokens)}")
    print(f"Complejidad teórica: O({len(tokens)}³) = O({len(tokens)**3}) operaciones")
    
    table, accepted = parser.parse(tokens)
    
    parser.print_table(table, tokens)
    
    if accepted:
        print("✓ CADENA ACEPTADA por la gramática")
    else:
        print("✗ CADENA RECHAZADA por la gramática")
    
    return accepted


if __name__ == "__main__":
    ejemplo_cyk()