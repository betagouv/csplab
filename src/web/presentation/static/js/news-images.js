const images = document.querySelectorAll('[data-news-image] img');

images.forEach((image) => {
  const removeBlock = () => image.closest('[data-news-image]').remove();
  image.addEventListener('error', removeBlock);
  if (image.complete && image.naturalWidth === 0) removeBlock();
});
