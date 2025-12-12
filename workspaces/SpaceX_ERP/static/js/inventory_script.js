document.addEventListener('DOMContentLoaded', () => {
    // Initialize any necessary JavaScript for the inventory module here

    // Example: Add event listener for search functionality
    const searchInput = document.getElementById('search-input');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            const query = this.value;
            filterProducts(query);
        });
    }

    function filterProducts(query) {
        // Fetch product list from server with search query
        fetch(`/inventory/products?search=${encodeURIComponent(query)}`)
            .then(response => response.json())
            .then(data => {
                const productList = document.getElementById('product-list');
                productList.innerHTML = ''; // Clear existing list

                data.forEach(product => {
                    const productItem = document.createElement('li');
                    productItem.textContent = `${product.name} - SKU: ${product.sku}`;
                    productList.appendChild(productItem);
                });
            })
            .catch(error => console.error('Error fetching products:', error));
    }

    // Example: Add event listener for form submission
    const productForm = document.getElementById('product-form');
    if (productForm) {
        productForm.addEventListener('submit', function(event) {
            event.preventDefault();
            const formData = new FormData(this);
            const data = {};
            formData.forEach((value, key) => {
                data[key] = value;
            });

            // Determine if it's a create or update operation
            const productId = document.getElementById('product-id').value;
            const url = productId ? `/inventory/products/${productId}` : '/inventory/products';
            const method = productId ? 'PUT' : 'POST';

            fetch(url, {
                method: method,
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            })
            .then(response => response.json())
            .then(data => {
                alert(`Product ${method === 'POST' ? 'created' : 'updated'} successfully!`);
                window.location.href = '/inventory/products'; // Redirect to product list page
            })
            .catch(error => console.error('Error submitting form:', error));
        });
    }

    // Example: Add event listener for delete button
    const deleteButtons = document.querySelectorAll('.delete-product-button');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(event) {
            event.preventDefault();
            const productId = this.getAttribute('data-product-id');

            if (confirm('Are you sure you want to delete this product?')) {
                fetch(`/inventory/products/${productId}`, {
                    method: 'DELETE'
                })
                .then(response => response.json())
                .then(data => {
                    alert('Product deleted successfully!');
                    window.location.href = '/inventory/products'; // Redirect to product list page
                })
                .catch(error => console.error('Error deleting product:', error));
            }
        });
    });
});