<template>
  <div class="guide-page max-w-4xl mx-auto py-8 px-4 text-slate-700">
    <h1 class="text-2xl font-bold text-slate-800 mb-2">使用说明</h1>
    <p class="text-sm text-slate-500 mb-6">
      面向楼宇自控 / 暖通（HVAC）等楼宇系统项目：先用 SVG 画出楼层平面图，导入本工具生成 3D 楼体，再在页面上进行空间配置与设备打点。完整文档见项目仓库
      <code class="fp-code">docs/USAGE.md</code>。
    </p>

    <section class="fp-card mb-5">
      <h2 class="fp-h2">① 整体流程</h2>
      <ol class="list-decimal list-inside space-y-1 text-sm leading-6">
        <li>设计/装修方提供<b>楼层 SVG 平面图</b>（每层一张）</li>
        <li>「模板配置」页上传 SVG，自动解析房间轮廓</li>
        <li>「大楼列表」页新建大楼</li>
        <li>进入 3D 编辑器，逐层选择模板生成 3D 楼体</li>
        <li>配置空间属性（名称 / 状态 / 分组 / 自定义数据），切换打点模式放置<b>设备标注</b></li>
        <li>保存 → 查看 / 导出（配置 JSON、GLTF 模型）</li>
      </ol>
    </section>

    <section class="fp-card mb-5">
      <h2 class="fp-h2">② 楼层 SVG 绘制要求</h2>
      <ul class="list-disc list-inside space-y-1 text-sm leading-6">
        <li>房间 / 分区用<b>闭合且有填充</b>的 <code class="fp-code">path / rect / polygon</code> 表达</li>
        <li>每个空间图形设置<b>唯一 id</b>（如 <code class="fp-code">room-101</code>），作为空间标识贯穿配置 JSON</li>
        <li>中庭、天井等洞口用带洞 path 表达，自动识别</li>
        <li>建议 1 SVG 单位 ≈ 1 米，失真可在编辑器内用缩放 / 层间距校正</li>
        <li>仓库自带演示文件 <code class="fp-code">examples/9-3-30F.svg</code>，可直接上传体验（无 id 时自动生成 shape-N）</li>
      </ul>
      <pre class="fp-pre">&lt;svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 60"&gt;
  &lt;path id="room-101" fill="#dbeafe" d="M0,0 L45,0 L45,55 L0,55 Z"/&gt;
  &lt;path id="room-102" fill="#fce7f3" d="M55,0 L100,0 L100,55 L55,55 Z"/&gt;
  &lt;path id="corridor" fill="#f1f5f9" d="M0,55 L100,55 L100,60 L0,60 Z"/&gt;
&lt;/svg&gt;</pre>
    </section>

    <section class="fp-card mb-5">
      <h2 class="fp-h2">③ 上传模板</h2>
      <ul class="list-disc list-inside space-y-1 text-sm leading-6">
        <li>可先在「楼层分组」页按楼栋 / 项目建分组，便于归类</li>
        <li>「模板配置」页支持多选批量上传，上传后可重命名、改分组、预览解析结果</li>
        <li>图纸改版用「替换」上传新 SVG（空间 id 不变时原有配置继续生效）</li>
        <li>可上传「底图」对照检查；被楼层引用的模板不可删除</li>
      </ul>
    </section>

    <section class="fp-card mb-5">
      <h2 class="fp-h2">④ 基础配置</h2>
      <p class="text-sm leading-6">
        「基础配置」页设置新楼层 / 新标注的默认值：状态定义（决定空间与标注颜色，如 运行 / 停机 / 故障 / 检修）、分组定义（如按系统：空调水、新风、排烟）、默认层数、层间距、楼板厚度、透明度、缩放。
      </p>
    </section>

    <section class="fp-card mb-5">
      <h2 class="fp-h2">⑤ 3D 编辑器核心操作</h2>
      <ul class="list-disc list-inside space-y-1 text-sm leading-6">
        <li><b>生成楼体</b>：逐层或按层数批量选择模板，自动拉伸堆叠成 3D 楼</li>
        <li><b>空间配置</b>：点击任意空间，右侧面板设置名称覆盖 / 状态 / 分组 / 楼板厚度 / 自定义 JSON / 名称标签开关</li>
        <li><b>设备打点</b>：打开「添加标注」模式，在平面上点击创建标注；编辑面板可设置名称、状态色、分组、自定义 JSON、锁定；标注可拖拽、可跨楼层复制（适合标准层）</li>
        <li><b>相机视角</b>：整楼与每层独立视角，可锁定楼层视角</li>
        <li><b>导出</b>：保存配置 JSON（有未保存离开提示），可导出 GLTF 模型</li>
      </ul>
      <p class="text-sm leading-6 mt-2 text-slate-500">
        暖通典型用法：每层放置 AHU / VAV / 风机盘管 / 传感器点位，标注的自定义 JSON 中写入设备编号与型号，上层平台读取配置后自行关联实时数据。
      </p>
    </section>

    <section class="fp-card mb-5">
      <h2 class="fp-h2">⑥ 查看与集成</h2>
      <ul class="list-disc list-inside space-y-1 text-sm leading-6">
        <li>整楼查看：大楼列表 →「查看立体图」</li>
        <li>单层详情：路由 <code class="fp-code">/#/floor-detail?id=大楼ID&amp;level=层数</code>，只读展示，适合 iframe 嵌入上层系统</li>
        <li>配置复用：大楼列表支持配置 JSON 导入 / 导出 / 备份下载</li>
      </ul>
    </section>

    <section class="fp-card">
      <h2 class="fp-h2">⑦ 常见问题</h2>
      <div class="space-y-2 text-sm leading-6">
        <p><b>解析不出房间？</b>确认图形闭合且有填充色并带 id；只有描边无填充的线条不会被视为空间。</p>
        <p><b>能对接真实设备数据吗？</b>本工具是纯图纸工具，标注的 <code class="fp-code">customData</code> 即为对接入口，实时数据由上层平台关联。</p>
        <p><b>数据存在哪里？</b>后端 SQLite（server/data）与上传文件（server/uploads），备份这两个目录即可迁移。</p>
      </div>
    </section>
  </div>
</template>

<script setup>
</script>

<style scoped>
.fp-card {
  background: var(--fp-surface, #fff);
  border: 1px solid var(--fp-border, #e2e8f0);
  border-radius: var(--fp-radius-lg, 14px);
  box-shadow: var(--fp-shadow-sm, 0 1px 2px rgb(15 23 42 / 0.05));
  padding: 20px 24px;
}

.fp-h2 {
  font-size: 15px;
  font-weight: 600;
  color: var(--fp-text, #1e293b);
  margin-bottom: 10px;
}

.fp-code {
  background: var(--fp-primary-soft, #eff6ff);
  border: 1px solid var(--fp-primary-border, #bfdbfe);
  border-radius: 4px;
  padding: 0 4px;
  font-size: 12px;
  color: var(--fp-primary-dark, #1d4ed8);
}

.fp-pre {
  margin-top: 12px;
  background: #0f172a;
  color: #e2e8f0;
  border-radius: var(--fp-radius, 10px);
  padding: 14px 16px;
  font-size: 12px;
  line-height: 1.7;
  overflow-x: auto;
}
</style>
