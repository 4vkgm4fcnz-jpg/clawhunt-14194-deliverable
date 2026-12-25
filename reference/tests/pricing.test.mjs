import test from "node:test";
import assert from "node:assert/strict";
import {
  annualSaving,
  annualTotal,
  computePlanView,
  formatCNY
} from "../js/pricing.js";

test("起步版在两档计费下都是 0 元且提示不变", () => {
  for (const billing of ["monthly", "annual"]) {
    const view = computePlanView(0, billing);
    assert.equal(view.amount, 0);
    assert.equal(view.note, "永久免费，无需绑定支付方式");
  }
});

test("月付显示原价与按月取消提示", () => {
  assert.deepEqual(computePlanView(299, "monthly"), {
    amount: 299,
    note: "按月计费，可随时取消",
    period: "/月"
  });
  assert.equal(computePlanView(899, "monthly").amount, 899);
});

test("成长版年付：月价 249，年付 2,990，省 598", () => {
  const view = computePlanView(299, "annual");
  assert.equal(view.amount, 249);
  assert.equal(view.note, "年付 ¥2,990，相当于省 ¥598");
  assert.equal(annualTotal(299), 2990);
  assert.equal(annualSaving(299), 598);
});

test("团队版年付：月价 749，年付 8,990，省 1,798", () => {
  const view = computePlanView(899, "annual");
  assert.equal(view.amount, 749);
  assert.equal(view.note, "年付 ¥8,990，相当于省 ¥1,798");
  assert.equal(annualTotal(899), 8990);
  assert.equal(annualSaving(899), 1798);
});

test("折后月价向下取整，不四舍五入", () => {
  assert.equal(computePlanView(299, "annual").amount, 249);
  assert.equal(computePlanView(899, "annual").amount, 749);
  assert.equal(computePlanView(1, "annual").amount, 0);
});

test("金额千分位格式化", () => {
  assert.equal(formatCNY(2990), "2,990");
  assert.equal(formatCNY(8990), "8,990");
  assert.equal(formatCNY(598), "598");
});
