class LL1Parser:
    """
    Analizador sintáctico descendente predictivo LL(1)
    Complejidad: O(n) donde n es la longitud de la cadena
    """
    
    def __init__(self):
        # Gramática en formato adecuado para LL(1)
        self.grammar = {}
        self.first = {}
        self.follow = {}
        self.parse_table = {}
        self.start_symbol = 'S'
        
    def add_production(self, lhs, rhs):
        """
        Añade una producción
        lhs: no terminal izquierdo
        rhs: lista de símbolos en la derecha (pueden ser terminales o no terminales)
        """
        if lhs not in self.grammar:
            self.grammar[lhs] = []
        self.grammar[lhs].append(rhs)
    
    def compute_first(self):
        """Calcula el conjunto FIRST para cada símbolo"""
        # Inicializar
        for nt in self.grammar:
            self.first[nt] = set()
        
        # Para terminales
        terminals = set()
        for productions in self.grammar.values():
            for rhs in productions:
                for symbol in rhs:
                    if symbol not in self.grammar:  # es terminal
                        terminals.add(symbol)
        
        for t in terminals:
            self.first[t] = {t}
        
        # Algoritmo de punto fijo para FIRST
        changed = True
        while changed:
            changed = False
            for nt, productions in self.grammar.items():
                for rhs in productions:
                    # FIRST de la producción
                    first_prod = set()
                    all_epsilon = True
                    
                    for symbol in rhs:
                        if symbol in self.grammar:  # no terminal
                            first_prod.update(self.first[symbol] - {'ε'})
                            if 'ε' not in self.first[symbol]:
                                all_epsilon = False
                                break
                        else:  # terminal
                            first_prod.add(symbol)
                            all_epsilon = False
                            break
                    
                    if all_epsilon:
                        first_prod.add('ε')
                    
                    # Actualizar FIRST del no terminal
                    if not first_prod.issubset(self.first[nt]):
                        self.first[nt].update(first_prod)
                        changed = True
    
    def compute_follow(self):
        """Calcula el conjunto FOLLOW para cada no terminal"""
        # Inicializar
        for nt in self.grammar:
            self.follow[nt] = set()
        
        # Regla 1: $ está en FOLLOW del símbolo inicial
        self.follow[self.start_symbol].add('$')
        
        changed = True
        while changed:
            changed = False
            for nt, productions in self.grammar.items():
                for rhs in productions:
                    # Para cada posición en la producción
                    for i, symbol in enumerate(rhs):
                        if symbol in self.grammar:  # es no terminal
                            # FIRST del resto después de symbol
                            rest = rhs[i+1:]
                            first_rest = set()
                            all_epsilon = True
                            
                            for s in rest:
                                if s in self.grammar:
                                    first_rest.update(self.first[s] - {'ε'})
                                    if 'ε' not in self.first[s]:
                                        all_epsilon = False
                                        break
                                else:
                                    first_rest.add(s)
                                    all_epsilon = False
                                    break
                            
                            if all_epsilon:
                                first_rest.add('ε')
                            
                            # Añadir FIRST(rest) - {ε} al FOLLOW de symbol
                            if not (first_rest - {'ε'}).issubset(self.follow[symbol]):
                                self.follow[symbol].update(first_rest - {'ε'})
                                changed = True
                            
                            # Si todo lo que sigue puede ser ε, añadir FOLLOW(nt)
                            if all_epsilon:
                                if not self.follow[nt].issubset(self.follow[symbol]):
                                    self.follow[symbol].update(self.follow[nt])
                                    changed = True
    
    def build_parse_table(self):
        """Construye la tabla de análisis LL(1)"""
        self.compute_first()
        self.compute_follow()
        
        self.parse_table = {}
        terminals = set()
        for productions in self.grammar.values():
            for rhs in productions:
                for symbol in rhs:
                    if symbol not in self.grammar:
                        terminals.add(symbol)
        terminals.add('$')
        
        # Inicializar tabla
        for nt in self.grammar:
            self.parse_table[nt] = {}
            for t in terminals:
                self.parse_table[nt][t] = None
        
        # Llenar tabla
        for nt, productions in self.grammar.items():
            for rhs in productions:
                # FIRST de la producción
                first_prod = set()
                all_epsilon = True
                
                for symbol in rhs:
                    if symbol in self.grammar:
                        first_prod.update(self.first[symbol] - {'ε'})
                        if 'ε' not in self.first[symbol]:
                            all_epsilon = False
                            break
                    else:
                        first_prod.add(symbol)
                        all_epsilon = False
                        break
                
                if all_epsilon:
                    first_prod.add('ε')
                
                # Para cada terminal en FIRST(α), añadir producción
                for terminal in first_prod:
                    if terminal != 'ε':
                        if self.parse_table[nt][terminal] is not None:
                            print(f"ADVERTENCIA: Conflicto en M[{nt}, {terminal}]")
                        self.parse_table[nt][terminal] = rhs
                
                # Si ε ∈ FIRST(α), añadir para cada terminal en FOLLOW(nt)
                if 'ε' in first_prod:
                    for terminal in self.follow[nt]:
                        if self.parse_table[nt][terminal] is not None:
                            print(f"ADVERTENCIA: Conflicto en M[{nt}, {terminal}]")
                        self.parse_table[nt][terminal] = rhs
    
    def parse(self, tokens):
        """
        Analiza una cadena de tokens usando la tabla LL(1)
        tokens: lista de palabras/tokens
        Retorna: booleano indicando si la cadena es aceptada
        """
        self.build_parse_table()
        
        # Agregar marcador de fin
        tokens = tokens + ['$']
        stack = ['$', self.start_symbol]
        pos = 0
        
        print("\n" + "="*60)
        print("ANÁLISIS LL(1) - PASO A PASO")
        print("="*60)
        print(f"{'Pila':<20} {'Entrada':<20} {'Acción':<30}")
        print("-"*70)
        
        while stack:
            top = stack[-1]
            current_token = tokens[pos]
            
            print(f"{' '.join(stack):<20} {' '.join(tokens[pos:]):<20} ", end="")
            
            if top == current_token:
                # Coincidencia
                stack.pop()
                pos += 1
                print(f"Coincide {top}")
                
            elif top in self.parse_table and current_token in self.parse_table[top]:
                # Aplicar producción
                production = self.parse_table[top][current_token]
                
                if production is None:
                    print(f"Error: No hay producción para {top} con {current_token}")
                    return False
                
                stack.pop()
                if production != ['ε']:  # No es producción epsilon
                    for symbol in reversed(production):
                        stack.append(symbol)
                print(f"Aplicar {top} → {' '.join(production)}")
                
            else:
                print(f"Error: No se puede analizar")
                return False
        
        # Verificar que se consumió toda la entrada
        success = pos == len(tokens) - 1
        
        if success:
            print("\n✓ CADENA ACEPTADA")
        else:
            print("\n✗ CADENA RECHAZADA")
        
        return success


# Ejemplo de uso con analizador LL(1)
def ejemplo_ll1():
    print("\n" + "█"*60)
    print("ANALIZADOR LL(1) - O(n)")
    print("█"*60)
    
    parser = LL1Parser()
    
    # Gramática LL(1) para lenguaje simple:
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
    print(f"Complejidad teórica: O({len(tokens)}) operaciones")
    
    result = parser.parse(tokens)
    
    return result


# Programa principal de comparación
if __name__ == "__main__":
    print("\n" + "▓"*60)
    print("COMPARACIÓN DE ALGORITMOS DE ANÁLISIS SINTÁCTICO")
    print("▓"*60)
    
    # Ejecutar CYK
    cyk_result = ejemplo_cyk()
    
    # Ejecutar LL(1)
    ll1_result = ejemplo_ll1()
    
    # Comparación de rendimiento
    print("\n" + "█"*60)
    print("COMPARACIÓN DE RENDIMIENTO")
    print("█"*60)
    
    n = 5  # longitud de ejemplo
    print(f"\nPara una cadena de longitud n = {n}:")
    print(f"- CYK (O(n³)): {n**3} operaciones teóricas")
    print(f"- LL(1) (O(n)): {n} operaciones teóricas")
    print(f"- Diferencia: {n**3 / n:.0f}x más rápido el analizador lineal")
    
    print("\nPara n = 100:")
    print(f"- CYK: {100**3:,} operaciones")
    print(f"- LL(1): 100 operaciones")
    print(f"- Diferencia: {100**3 / 100:,}x más rápido")
    
    print("\n" + "="*60)
    print("CONCLUSIÓN:")
    print("="*60)
    print("✓ CYK es más general pero O(n³)")
    print("✓ LL(1) es más eficiente pero requiere gramática determinista")
    print("✓ Para lenguajes de programación se prefiere analizadores lineales")
    print("✓ CYK es útil para gramáticas muy complejas o ambiguas")