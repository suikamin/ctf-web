let count = 0; // いいねの数

const btn = document.querySelector("#likeBtn");
const countDisplay = document.querySelector("#likeCount");

btn.addEventListener("click", () => {
  count = count + 1; // 1増やす
  countDisplay.textContent = count; // 画面を更新！
});