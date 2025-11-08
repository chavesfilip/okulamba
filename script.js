/* script.js */

document.addEventListener('DOMContentLoaded', function() {
    console.log('Casamento MVP Frontend Loaded');

    // Função para simular o AJAX Polling (Mock)
    function mockAjaxPolling() {
        const rsvpCountElement = document.getElementById('rsvp-confirmed-count');
        if (rsvpCountElement) {
            // Simulação de atualização a cada 5 segundos
            setInterval(() => {
                // Na vida real, faríamos uma chamada fetch/XMLHttpRequest para um endpoint como /api/rsvps/status
                // Exemplo: fetch('/api/rsvps/status').then(response => response.json()).then(data => { ... });
                
                // Mock: Apenas para mostrar que a funcionalidade está prevista
                console.log('Mock: A verificar atualizações de RSVP...');
                
            }, 5000);
        }
    }

    mockAjaxPolling();
    
    // Funcionalidade de PWA (Progressive Web App) Mock
    if ('serviceWorker' in navigator) {
        // Simulação de registo de Service Worker
        console.log('Mock: Service Worker registado para PWA.');
    }
});
