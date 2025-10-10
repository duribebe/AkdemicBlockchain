/**
 * Sets global configuration variables.
 */
(function() {
  const test = true;
	window.test = test;
  window.ENV = test ? 'test' : 'main';
  window.API_BASE = test ? 'https://api-test.genobank.io' : 'https://api.genobank.io';
  window.GENOBANK_ADDRESS = test ? '0x795faFFc58648e435E3bD3196C4F75F8EFc4b306' : '0x633F5500A87C3DbB9c15f4D41eD5A33DacaF4184';  
  window.ENCHUFATE_API = 'http://localhost:8081'
})();

/**
 * Draws a bar at the top of the webiste indicating when working in the testing
 * environment.
 */
(function() {
  if (window.ENV !== 'test') {
    return;
  } else {
    $([
      `<div style="display: block; background: red; padding: 16px 5px 16px 5px; text-align: center; color: white">`,
        `DEMO WEBSITE. This page is for testing our web server and page design.`,
      `</div>`
    ].join('')).prependTo($('body'));
  }
})();
