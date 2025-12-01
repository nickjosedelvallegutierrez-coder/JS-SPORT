// ========================================
// JS SPORT - Funcionalidad del Carrito
// ========================================

document.addEventListener('DOMContentLoaded', function() {
    
    // ========== ACTUALIZAR CANTIDAD EN CARRITO ==========
    const quantityControls = document.querySelectorAll('.quantity-controls-cart');
    
    quantityControls.forEach(control => {
        const minusBtn = control.querySelector('.qty-btn:first-child');
        const plusBtn = control.querySelector('.qty-btn:last-child');
        const input = control.querySelector('.qty-input');
        
        if (minusBtn && plusBtn && input) {
            minusBtn.addEventListener('click', function(e) {
                e.preventDefault();
                const currentValue = parseInt(input.value);
                const minValue = parseInt(input.min) || 1;
                if (currentValue > minValue) {
                    input.value = currentValue - 1;
                    updateItemTotal(control);
                }
            });
            
            plusBtn.addEventListener('click', function(e) {
                e.preventDefault();
                const currentValue = parseInt(input.value);
                const maxValue = parseInt(input.max) || 999;
                if (currentValue < maxValue) {
                    input.value = currentValue + 1;
                    updateItemTotal(control);
                }
            });
            
            input.addEventListener('change', function() {
                const value = parseInt(this.value);
                const min = parseInt(this.min) || 1;
                const max = parseInt(this.max) || 999;
                
                if (value < min) {
                    this.value = min;
                } else if (value > max) {
                    this.value = max;
                    showNotification(`Stock máximo: ${max} unidades`, 'warning');
                }
                
                updateItemTotal(control);
            });
        }
    });
    
    // ========== ACTUALIZAR TOTAL DEL ITEM ==========
    function updateItemTotal(control) {
        const cartItem = control.closest('.cart-item');
        if (!cartItem) return;
        
        const input = control.querySelector('.qty-input');
        const priceElement = cartItem.querySelector('.item-price');
        const totalElement = cartItem.querySelector('.item-total strong');
        
        if (input && priceElement && totalElement) {
            const quantity = parseInt(input.value);
            const price = parseFloat(priceElement.textContent.replace(/[^0-9.-]+/g, ''));
            const total = quantity * price;
            
            totalElement.textContent = '$' + total.toLocaleString('es-CO', {
                minimumFractionDigits: 0,
                maximumFractionDigits: 0
            });
            
            // Actualizar resumen del carrito
            updateCartSummary();
        }
    }
    
    // ========== ACTUALIZAR RESUMEN DEL CARRITO ==========
    function updateCartSummary() {
        const cartItems = document.querySelectorAll('.cart-item');
        let subtotal = 0;
        let totalItems = 0;
        
        cartItems.forEach(item => {
            const quantityInput = item.querySelector('.qty-input');
            const priceElement = item.querySelector('.item-price');
            
            if (quantityInput && priceElement) {
                const quantity = parseInt(quantityInput.value);
                const price = parseFloat(priceElement.textContent.replace(/[^0-9.-]+/g, ''));
                
                subtotal += quantity * price;
                totalItems += quantity;
            }
        });
        
        // Actualizar subtotal
        const subtotalElement = document.querySelector('.summary-value');
        if (subtotalElement) {
            subtotalElement.textContent = '$' + subtotal.toLocaleString('es-CO', {
                minimumFractionDigits: 0,
                maximumFractionDigits: 0
            });
        }
        
        // Actualizar cantidad de items
        const itemsCountElement = document.querySelector('.summary-details .summary-row:first-child span');
        if (itemsCountElement) {
            itemsCountElement.textContent = `Subtotal (${totalItems} items):`;
        }
        
        // Actualizar total (subtotal + envío)
        const shippingElement = document.querySelector('.summary-details .summary-row:nth-child(2) .summary-value');
        const totalElement = document.querySelector('.summary-value-total');
        
        if (shippingElement && totalElement) {
            const shipping = parseFloat(shippingElement.textContent.replace(/[^0-9.-]+/g, ''));
            const total = subtotal + shipping;
            
            totalElement.textContent = '$' + total.toLocaleString('es-CO', {
                minimumFractionDigits: 0,
                maximumFractionDigits: 0
            });
        }
        
        // Actualizar contador del carrito en el header
        const cartCount = document.querySelector('.cart-count');
        if (cartCount) {
            cartCount.textContent = totalItems;
        }
    }
    
    // ========== ELIMINAR ITEM DEL CARRITO ==========
    const removeButtons = document.querySelectorAll('.btn-remove');
    
    removeButtons.forEach(button => {
        button.closest('form').addEventListener('submit', function(e) {
            e.preventDefault();
            
            if (confirm('¿Estás seguro de eliminar este producto del carrito?')) {
                const cartItem = this.closest('.cart-item');
                
                // Animación de salida
                cartItem.style.transition = 'all 0.3s ease';
                cartItem.style.opacity = '0';
                cartItem.style.transform = 'translateX(-100%)';
                
                setTimeout(() => {
                    // Enviar el formulario
                    this.submit();
                }, 300);
            }
        });
    });
    
    // ========== VALIDAR ANTES DE CHECKOUT ==========
    const checkoutButton = document.querySelector('.btn-checkout');
    
    if (checkoutButton) {
        checkoutButton.addEventListener('click', function(e) {
            const cartItems = document.querySelectorAll('.cart-item');
            
            if (cartItems.length === 0) {
                e.preventDefault();
                showNotification('Tu carrito está vacío', 'warning');
                return;
            }
            
            // Verificar stock antes de proceder
            let hasStockIssues = false;
            
            cartItems.forEach(item => {
                const quantityInput = item.querySelector('.qty-input');
                const maxStock = parseInt(quantityInput.max);
                const currentQuantity = parseInt(quantityInput.value);
                
                if (currentQuantity > maxStock) {
                    hasStockIssues = true;
                }
            });
            
            if (hasStockIssues) {
                e.preventDefault();
                showNotification('Algunos productos exceden el stock disponible', 'error');
            }
        });
    }
    
    // ========== GUARDAR CARRITO EN LOCALSTORAGE (TEMPORAL) ==========
    function saveCartToLocal() {
        const cartItems = [];
        
        document.querySelectorAll('.cart-item').forEach(item => {
            const productId = item.dataset.productId;
            const tallaId = item.dataset.tallaId;
            const quantity = item.querySelector('.qty-input').value;
            
            if (productId && tallaId) {
                cartItems.push({
                    productId: productId,
                    tallaId: tallaId,
                    quantity: parseInt(quantity)
                });
            }
        });
        
        // Nota: LocalStorage no está disponible en artifacts, 
        // pero este código funcionaría en un entorno normal
        // localStorage.setItem('js_sport_cart', JSON.stringify(cartItems));
    }
    
    // ========== AUTO-GUARDAR CAMBIOS ==========
    let autoSaveTimeout;
    
    document.querySelectorAll('.qty-input').forEach(input => {
        input.addEventListener('change', function() {
            clearTimeout(autoSaveTimeout);
            
            autoSaveTimeout = setTimeout(() => {
                saveCartToLocal();
                showNotification('Carrito actualizado', 'success');
            }, 1000);
        });
    });
    
    // ========== APLICAR CUPÓN DE DESCUENTO ==========
    const couponForm = document.getElementById('couponForm');
    
    if (couponForm) {
        couponForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const couponInput = this.querySelector('input[name="coupon"]');
            const couponCode = couponInput.value.trim().toUpperCase();
            
            if (!couponCode) {
                showNotification('Ingresa un código de cupón', 'warning');
                return;
            }
            
            // Aquí iría la llamada al servidor para validar el cupón
            showLoading();
            
            // Simulación de validación
            setTimeout(() => {
                hideLoading();
                
                // Ejemplo de cupones válidos
                const validCoupons = {
                    'JSSPORT10': 10,
                    'DESCUENTO20': 20,
                    'PRIMERA50': 50
                };
                
                if (validCoupons[couponCode]) {
                    const discount = validCoupons[couponCode];
                    applyCouponDiscount(discount);
                    showNotification(`¡Cupón aplicado! ${discount}% de descuento`, 'success');
                    couponInput.value = '';
                } else {
                    showNotification('Cupón inválido o expirado', 'error');
                }
            }, 1000);
        });
    }
    
    // ========== APLICAR DESCUENTO ==========
    function applyCouponDiscount(percentage) {
        const subtotalElement = document.querySelector('.summary-value');
        
        if (subtotalElement) {
            const subtotal = parseFloat(subtotalElement.textContent.replace(/[^0-9.-]+/g, ''));
            const discount = (subtotal * percentage) / 100;
            const newSubtotal = subtotal - discount;
            
            // Crear fila de descuento si no existe
            let discountRow = document.querySelector('.discount-row');
            
            if (!discountRow) {
                discountRow = document.createElement('div');
                discountRow.className = 'summary-row discount-row';
                discountRow.innerHTML = `
                    <span style="color: #28a745;">Descuento (${percentage}%):</span>
                    <span class="summary-value" style="color: #28a745;">-$${discount.toLocaleString('es-CO', {
                        minimumFractionDigits: 0,
                        maximumFractionDigits: 0
                    })}</span>
                `;
                
                const summaryDivider = document.querySelector('.summary-divider');
                if (summaryDivider) {
                    summaryDivider.parentNode.insertBefore(discountRow, summaryDivider);
                }
            }
            
            updateCartSummary();
        }
    }
    
    // ========== CALCULAR ENVÍO BASADO EN UBICACIÓN ==========
    const shippingCalculator = document.getElementById('shippingCalculator');
    
    if (shippingCalculator) {
        shippingCalculator.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const city = this.querySelector('select[name="city"]').value;
            
            if (!city) {
                showNotification('Selecciona una ciudad', 'warning');
                return;
            }
            
            showLoading();
            
            setTimeout(() => {
                hideLoading();
                
                // Costos de envío por ciudad
                const shippingCosts = {
                    'barranquilla': 10000,
                    'cartagena': 12000,
                    'bogota': 15000,
                    'medellin': 15000,
                    'cali': 18000
                };
                
                const cost = shippingCosts[city] || 20000;
                
                const shippingElement = document.querySelector('.summary-details .summary-row:nth-child(2) .summary-value');
                if (shippingElement) {
                    shippingElement.textContent = '$' + cost.toLocaleString('es-CO', {
                        minimumFractionDigits: 0,
                        maximumFractionDigits: 0
                    });
                    
                    updateCartSummary();
                    showNotification(`Costo de envío actualizado: $${cost.toLocaleString('es-CO')}`, 'success');
                }
            }, 800);
        });
    }
    
    // ========== CONTINUAR COMPRANDO ==========
    const continueShoppingBtn = document.querySelector('.btn-continue-shopping');
    
    if (continueShoppingBtn) {
        continueShoppingBtn.addEventListener('click', function(e) {
            // Guardar el carrito actual
            saveCartToLocal();
        });
    }
    
    // ========== VACIAR CARRITO ==========
    const clearCartBtn = document.getElementById('clearCart');
    
    if (clearCartBtn) {
        clearCartBtn.addEventListener('click', function(e) {
            e.preventDefault();
            
            if (confirm('¿Estás seguro de vaciar todo el carrito?')) {
                showLoading();
                
                // Aquí iría la llamada al servidor
                setTimeout(() => {
                    hideLoading();
                    window.location.reload();
                }, 500);
            }
        });
    }
    
    // ========== COMPARTIR CARRITO ==========
    const shareCartBtn = document.getElementById('shareCart');
    
    if (shareCartBtn) {
        shareCartBtn.addEventListener('click', function() {
            const cartUrl = window.location.href;
            
            if (navigator.share) {
                navigator.share({
                    title: 'Mi Carrito - JS SPORT',
                    text: 'Mira los productos que quiero comprar',
                    url: cartUrl
                }).then(() => {
                    showNotification('Carrito compartido', 'success');
                }).catch(() => {
                    copyToClipboard(cartUrl);
                });
            } else {
                copyToClipboard(cartUrl);
            }
        });
    }
    
    // ========== ANIMACIONES ==========
    function animateCartUpdate() {
        const cartSummary = document.querySelector('.cart-summary');
        
        if (cartSummary) {
            cartSummary.style.transition = 'all 0.3s ease';
            cartSummary.style.transform = 'scale(1.02)';
            
            setTimeout(() => {
                cartSummary.style.transform = 'scale(1)';
            }, 300);
        }
    }
    
    // ========== INICIALIZACIÓN ==========
    // Calcular totales al cargar la página
    updateCartSummary();
    
    // Agregar eventos a botones de actualizar
    const updateButtons = document.querySelectorAll('.btn-update-cart');
    updateButtons.forEach(button => {
        button.addEventListener('click', function() {
            animateCartUpdate();
        });
    });
    
});

// ========== FUNCIONES AUXILIARES ==========

function showLoading() {
    const loader = document.createElement('div');
    loader.className = 'cart-loader';
    loader.innerHTML = '<div class="spinner"></div>';
    document.body.appendChild(loader);
}

function hideLoading() {
    const loader = document.querySelector('.cart-loader');
    if (loader) {
        loader.remove();
    }
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `cart-notification cart-notification-${type}`;
    
    const icons = {
        success: 'fa-check-circle',
        error: 'fa-times-circle',
        warning: 'fa-exclamation-triangle',
        info: 'fa-info-circle'
    };
    
    notification.innerHTML = `
        <i class="fas ${icons[type]}"></i>
        <span>${message}</span>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.classList.add('show');
    }, 10);
    
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

function copyToClipboard(text) {
    const textarea = document.createElement('textarea');
    textarea.value = text;
    document.body.appendChild(textarea);
    textarea.select();
    document.execCommand('copy');
    document.body.removeChild(textarea);
    showNotification('Enlace copiado al portapapeles', 'success');
}

// ========== ESTILOS ADICIONALES ==========
const styles = `
    .cart-loader {
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: rgba(0, 0, 0, 0.5);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 9999;
    }
    
    .cart-loader .spinner {
        width: 50px;
        height: 50px;
        border: 5px solid rgba(255, 255, 255, 0.3);
        border-top-color: #fff;
        border-radius: 50%;
        animation: spin 1s linear infinite;
    }
    
    .cart-notification {
        position: fixed;
        top: 100px;
        right: -400px;
        background: white;
        padding: 15px 25px;
        border-radius: 10px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        display: flex;
        align-items: center;
        gap: 12px;
        z-index: 9999;
        transition: right 0.3s ease;
        max-width: 350px;
    }
    
    .cart-notification.show {
        right: 20px;
    }
    
    .cart-notification-success {
        border-left: 4px solid #28a745;
    }
    
    .cart-notification-error {
        border-left: 4px solid #dc3545;
    }
    
    .cart-notification-warning {
        border-left: 4px solid #ffc107;
    }
    
    .cart-notification-info {
        border-left: 4px solid #17a2b8;
    }
    
    .cart-notification i {
        font-size: 24px;
    }
    
    .cart-notification-success i {
        color: #28a745;
    }
    
    .cart-notification-error i {
        color: #dc3545;
    }
    
    .cart-notification-warning i {
        color: #ffc107;
    }
    
    .cart-notification-info i {
        color: #17a2b8;
    }
    
    @keyframes spin {
        to { transform: rotate(360deg); }
    }
`;

const styleSheet = document.createElement('style');
styleSheet.textContent = styles;
document.head.appendChild(styleSheet);

console.log('%c🛒 Carrito JS Cargado', 'color: #FF0000; font-size: 16px; font-weight: bold;');