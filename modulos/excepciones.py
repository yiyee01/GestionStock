class ProductoSinStock(Exception):
    def __init__(self, producto, disponible, pedido):
        self.producto = producto
        self.disponible = disponible
        self.pedido = pedido
        super().__init__(f"Stock insuficiente para {producto}. Disponible: {disponible}, Pedido: {pedido}")
        