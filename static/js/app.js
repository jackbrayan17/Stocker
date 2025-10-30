document.addEventListener('DOMContentLoaded', () => {
  const themeToggle = document.getElementById('themeToggle');
  const langToggle = document.getElementById('langToggle');
  const toasts = document.querySelectorAll('.toast');

  const translations = {
    fr: {
      toggle_language: 'EN',
      toggle_theme: '☀️',
      logout: 'Se déconnecter',
      dashboard: 'Dashboard',
      incoming: 'Entrées',
      outgoing: 'Sorties',
      manage_restaurants: 'Restaurants',
      manage_products: 'Produits',
      login_title: 'Connexion',
      login_subtitle: 'Gérez vos stocks en un clin d\'œil.',
      username: 'Identifiant',
      password: 'Mot de passe',
      login_cta: 'Se connecter',
      login_info: "Utilisez les identifiants fournis par l'administrateur.",
      dashboard_heading: "Vue d'ensemble",
      dashboard_subheading: "Suivez l'activité de vos stocks en temps réel.",
      period_daily: "Aujourd'hui",
      period_monthly: 'Ce mois',
      period_yearly: 'Cette année',
      select_restaurant: 'Choisissez un restaurant',
      spent: 'Dépenses',
      revenue: 'Revenus',
      profit: 'Résultat',
      top_sellers: 'Plats les plus vendus',
      inventory_alerts: 'Alertes de stock',
      no_data: 'Aucune donnée',
      no_alerts: 'Aucune alerte',
      stock_trends: 'Tendance des stocks',
      no_stats: 'Sélectionnez un restaurant pour voir les statistiques.',
      inventory_description: "Ajoutez des mouvements et consultez l'historique en temps réel.",
      template: 'Produit fréquent',
      choose_product: 'Choisir',
      product_name: 'Nom du produit',
      quantity: 'Quantité',
      unit: 'Unité',
      unit_price: 'Prix unitaire',
      total_price: 'Prix total',
      customer_name: 'Nom client',
      customer_phone: 'Numéro client',
      notes: 'Notes',
      save_movement: 'Enregistrer',
      history: 'Historique',
      date: 'Date',
      restaurants_heading: 'Restaurants',
      restaurants_subheading: 'Créez et administrez les comptes de vos partenaires.',
      create_restaurant: 'Créer un restaurant',
      institution_name: "Nom de l'institut",
      name: 'Nom affiché',
      manager_name: 'Nom du manager',
      institution_phone: "Téléphone de l'institut",
      manager_phone: 'Téléphone du manager',
      email: 'Email',
      website: 'Site web',
      address: 'Adresse',
      create: 'Créer',
      existing_restaurants: 'Restaurants existants',
      products_heading: 'Produits fréquents',
      products_subheading: 'Définissez les articles entrants et sortants pour accélérer la saisie.',
      add_product: 'Ajouter un produit',
      category: 'Catégorie',
      threshold: 'Seuil',
      save: 'Enregistrer',
      existing_products: 'Produits existants'
    },
    en: {
      toggle_language: 'FR',
      toggle_theme: '🌙',
      logout: 'Log out',
      dashboard: 'Dashboard',
      incoming: 'Incoming',
      outgoing: 'Outgoing',
      manage_restaurants: 'Restaurants',
      manage_products: 'Products',
      login_title: 'Sign in',
      login_subtitle: 'Manage your stock in seconds.',
      username: 'Username',
      password: 'Password',
      login_cta: 'Sign in',
      login_info: 'Use the credentials provided by the administrator.',
      dashboard_heading: 'Overview',
      dashboard_subheading: 'Track your stock activity in real time.',
      period_daily: 'Today',
      period_monthly: 'This month',
      period_yearly: 'This year',
      select_restaurant: 'Select a restaurant',
      spent: 'Expenses',
      revenue: 'Revenue',
      profit: 'Result',
      top_sellers: 'Top selling dishes',
      inventory_alerts: 'Stock alerts',
      no_data: 'No data',
      no_alerts: 'No alerts',
      stock_trends: 'Stock trends',
      no_stats: 'Select a restaurant to view statistics.',
      inventory_description: 'Add movements and review history in real time.',
      template: 'Frequent product',
      choose_product: 'Choose',
      product_name: 'Product name',
      quantity: 'Quantity',
      unit: 'Unit',
      unit_price: 'Unit price',
      total_price: 'Total price',
      customer_name: 'Customer name',
      customer_phone: 'Customer phone',
      notes: 'Notes',
      save_movement: 'Save',
      history: 'History',
      date: 'Date',
      restaurants_heading: 'Restaurants',
      restaurants_subheading: 'Create and administer partner accounts.',
      create_restaurant: 'Create a restaurant',
      institution_name: 'Institution name',
      name: 'Display name',
      manager_name: 'Manager name',
      institution_phone: 'Institution phone',
      manager_phone: 'Manager phone',
      email: 'Email',
      website: 'Website',
      address: 'Address',
      create: 'Create',
      existing_restaurants: 'Existing restaurants',
      products_heading: 'Frequent products',
      products_subheading: 'Define default incoming and outgoing items.',
      add_product: 'Add a product',
      category: 'Category',
      threshold: 'Threshold',
      save: 'Save',
      existing_products: 'Existing products'
    }
  };

  const storedTheme = localStorage.getItem('theme');
  const storedLang = localStorage.getItem('lang') || 'fr';

  if (storedTheme) {
    document.documentElement.setAttribute('data-theme', storedTheme);
    if (themeToggle) {
      themeToggle.textContent = storedTheme === 'dark' ? '🌙' : '☀️';
    }
  }

  switchLanguage(storedLang);

  themeToggle?.addEventListener('click', () => {
    const current = document.documentElement.getAttribute('data-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('theme', next);
    themeToggle.textContent = next === 'dark' ? '🌙' : '☀️';
  });

  langToggle?.addEventListener('click', () => {
    const nextLang = langToggle.dataset.lang === 'en' ? 'fr' : 'en';
    switchLanguage(nextLang);
  });

  function switchLanguage(lang) {
    const dict = translations[lang];
    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const key = el.dataset.i18n;
      if (dict[key]) {
        if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') {
          el.placeholder = dict[key];
        } else {
          el.textContent = dict[key];
        }
      }
    });
    if (langToggle) {
      langToggle.dataset.lang = lang;
      langToggle.textContent = translations[lang].toggle_language;
    }
    localStorage.setItem('lang', lang);
  }

  toasts.forEach((toast) => {
    const closeBtn = toast.querySelector('.toast-close');
    const closeToast = () => toast.remove();
    closeBtn?.addEventListener('click', closeToast);
    setTimeout(closeToast, 4500);
  });

  const stockCanvas = document.getElementById('stockChart');
  if (stockCanvas) {
    const endpoint = stockCanvas.dataset.endpoint;
    fetch(endpoint)
      .then((res) => res.json())
      .then((data) => {
        const labels = data.map((item) => item.product);
        const balances = data.map((item) => item.balance);
        const thresholds = data.map((item) => item.threshold);
        new Chart(stockCanvas, {
          type: 'bar',
          data: {
            labels,
            datasets: [
              {
                label: 'Stock disponible',
                data: balances,
                backgroundColor: 'rgba(11, 87, 208, 0.65)',
                borderRadius: 12,
              },
              {
                label: 'Seuil',
                data: thresholds,
                type: 'line',
                borderColor: '#d93025',
                borderWidth: 2,
                tension: 0.4,
                fill: false,
              }
            ]
          },
          options: {
            responsive: true,
            animation: {
              duration: 600,
              easing: 'easeOutQuart'
            },
            plugins: {
              legend: {
                labels: {
                  color: getComputedStyle(document.documentElement).getPropertyValue('--text')
                }
              }
            },
            scales: {
              x: {
                ticks: {
                  color: getComputedStyle(document.documentElement).getPropertyValue('--muted')
                }
              },
              y: {
                ticks: {
                  color: getComputedStyle(document.documentElement).getPropertyValue('--muted')
                }
              }
            }
          }
        });
      });
  }

  const productSelect = document.querySelector('select[name="product_id"]');
  const productName = document.querySelector('input[name="product_name"]');

  productSelect?.addEventListener('change', (event) => {
    const option = event.target.selectedOptions[0];
    if (option && option.textContent) {
      productName.value = option.textContent.trim();
    }
  });

  // Smooth transitions for cards on scroll
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
        }
      });
    },
    { threshold: 0.1 }
  );

  document.querySelectorAll('.card').forEach((card) => observer.observe(card));
});
