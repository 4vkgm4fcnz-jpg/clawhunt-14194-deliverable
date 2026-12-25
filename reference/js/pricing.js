/**
 * 价格计算（纯函数，零 DOM 依赖，可在浏览器与 Node 中直接测试）。
 * 口径：年付 = 10 个月价格（使用 12 个月）；折后月价向下取整到整元。
 */

export const BILLING_NOTES = {
  monthly: "按月计费，随时取消。",
  annual: "年付一次性支付 10 个月费用，可使用 12 个月。"
};

export function formatCNY(value) {
  return new Intl.NumberFormat("zh-CN", { maximumFractionDigits: 0 }).format(value);
}

export function annualTotal(monthly) {
  return monthly * 10;
}

export function annualSaving(monthly) {
  return monthly * 2;
}

export function computePlanView(monthly, billing) {
  if (!Number.isFinite(monthly) || monthly <= 0) {
    return { amount: 0, note: "永久免费，无需绑定支付方式", period: "/月" };
  }
  if (billing === "annual") {
    const amount = Math.floor((monthly * 10) / 12);
    return {
      amount,
      note: `年付 ¥${formatCNY(annualTotal(monthly))}，相当于省 ¥${formatCNY(annualSaving(monthly))}`,
      period: "/月"
    };
  }
  return { amount: monthly, note: "按月计费，可随时取消", period: "/月" };
}
