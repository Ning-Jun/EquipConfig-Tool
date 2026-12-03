<template>
  <div id="canvas-container" ref="canvasContainer" class="relative">
    <template v-if="!viewerOnly || enableTagEdit">
      <el-drawer
        v-model="editorDrawersVisible"
        direction="ltr"
        size="320px"
        :modal="false"
        modal-penetrable
        :lock-scroll="false"
        :show-close="false"
        :with-header="false"
        :close-on-click-modal="false"
        :close-on-press-escape="false"
        class="drawing-side-drawer drawing-left-drawer"
      >
      <div class="h-full flex flex-col overflow-hidden">
        <div class="flex-1 min-h-0 overflow-y-auto custom-scrollbar  ">
        <div v-if="backRoute">
          <el-button size="small" @click="router.push(backRoute)">← 返回大楼列表</el-button>
        </div>
        <div />
        <div v-if="buildingId" class="text-xs text-slate-500 leading-5">
          <div class="font-semibold text-slate-700">{{ buildingName || '未命名大楼' }}</div>
          <div>ID: {{ buildingId }}</div>
        </div>

        <div class="flex flex-col gap-6">
          <section v-if="!tagsOnlyMode" class="order-first">
            <div class="flex justify-between items-center mb-3">
              <label class="text-[11px] font-bold text-slate-400 uppercase tracking-widest"
                >1. 楼层详情</label
              >
              <div class="flex items-center gap-2">
                <el-button type="primary" link size="small" @click="addFloor">新增楼层</el-button>
              </div>
            </div>
            <div
              id="floor-list"
              class=" overflow-y-auto pr-2 custom-scrollbar space-y-2 border-l-2 border-slate-50 pl-2"
            >
              <div v-for="floor in floorsDesc" :key="floor.level">
                <div
                  class="floor-item p-3 bg-white rounded-xl border border-slate-100 shadow-sm flex items-center gap-3"
                  :class="{ active: floor.level === selectedFloorLevel }"
                  @click="handleFloorClick(floor.level, $event)"
                >
                  <div class="floor-badge">F{{ floor.level }}</div>
                  <div class="flex-1 overflow-hidden">
                    <div class="flex justify-end items-center mb-1">
                      <el-popover placement="bottom-end" trigger="click" width="140">
                        <template #reference>
                          <el-button type="primary" link size="small" @click.stop> 操作 </el-button>
                        </template>
                        <div class="flex flex-col items-stretch gap-1">
                          <div>
                            <el-button
                              type="primary"
                              link
                              size="small"
                              @click.stop="insertFloorUp(floor.level)"
                            >
                              向上插入一层
                            </el-button>
                          </div>
                          <div>
                            <el-button
                              type="primary"
                              link
                              size="small"
                              @click.stop="insertFloorDown(floor.level)"
                            >
                              向下插入一层
                            </el-button>
                          </div>
                          <div>
                            <el-button
                              type="primary"
                              link
                              size="small"
                              @click.stop="openCopyFloorDialog(floor.level)"
                            >
                              复制楼层
                            </el-button>
                          </div>
                          <div>
                            <el-button
                              type="primary"
                              link
                              size="small"
                              @click.stop="openCopyTagsDialog(floor.level)"
                            >
                              复制标注数据
                            </el-button>
                          </div>
                          <div>
                            <el-button
                              type="danger"
                              link
                              size="small"
                              @click.stop="removeFloor(floor.level)"
                            >
                              删除楼层
                            </el-button>
                          </div>
                        </div>
                      </el-popover>
                    </div>

                    <el-cascader
                      v-model="floor.templateId"
                      :options="templateCascaderOptions"
                      :props="templateCascaderProps"
                      filterable
                      clearable
                      class="w-full"
                      placeholder="选择模板"
                    />
                    <el-input
                      v-model="floor.name"
                      size="small"
                      placeholder="楼层名称"
                      class="mt-2"
                    />
                  </div>
                </div>
              </div>
            </div>
          </section>

          <section v-if="!tagsOnlyMode" class="space-y-4">
            <label class="text-[11px] font-bold text-slate-400 uppercase tracking-widest"
              >4. 规模控制</label
            >
            <div class="grid grid-cols-2 gap-3">
              <div>
                <span class="text-[10px] text-slate-400 block mb-1">当前楼层数</span>
                <div
                  class="h-8 px-3 rounded-lg border border-slate-200 bg-slate-50 text-slate-700 text-sm flex items-center"
                >
                  {{ floorCount }} 层
                </div>
              </div>
              <div>
                <span class="text-[10px] text-slate-400 block mb-1">层间距 (m)</span>
                <el-input-number
                  v-model="floorGap"
                  :min="4"
                  :step="0.5"
                  size="small"
                  class="w-full"
                />
              </div>
            </div>
            <div>
              <span class="text-[10px] text-slate-400 block mb-1">楼层厚度 (m)</span>
              <el-input-number
                v-model="floorThickness"
                :min="0"
                :step="0.1"
                size="small"
                class="w-full"
              />
            </div>
            <div>
              <span class="text-[10px] text-slate-400 block mb-1">整体透明度</span>
              <el-slider
                v-model="roomOpacity"
                :min="0.1"
                :max="1"
                :step="0.05"
                show-input
                size="small"
              />
            </div>
            <div>
              <span class="text-[10px] text-slate-400 block mb-1">视图缩放</span>
              <el-input-number
                v-model="viewScale"
                :min="0.2"
                :max="3"
                :step="0.1"
                size="small"
                class="w-full"
                @change="applyViewScale"
              />
            </div>
          </section>

          <section v-if="allowImport && !tagsOnlyMode">
            <div class="flex justify-between items-center mb-3">
              <label class="text-[11px] font-bold text-slate-400 uppercase tracking-widest"
                >5. 预览导入</label
              >
              <el-button type="primary" link size="small" @click="openJsonUploadDialog">
                导入 JSON
              </el-button>
            </div>
            <p class="text-[11px] text-slate-400">上传配置 JSON 后会自动刷新楼体预览。</p>
          </section>
        </div>

        <div v-if="!tagsOnlyMode" class="pt-4 border-t border-slate-100 space-y-3">
          <div class="space-y-2">
            <div>
              <el-button v-if="buildingId" type="primary" class="w-full" @click="saveBuildingConfig">
                保存到后端
              </el-button>
            </div>
            <div>
              <el-button type="primary" class="w-full" @click="exportJson">导出 JSON</el-button>
            </div>
            <div>
              <el-button type="primary" class="w-full" @click="exportGltf">导出 GLTF</el-button>
            </div>
            <div>
              <el-button type="primary" class="w-full" @click="handlePreviewUpdate"
                >更新场景预览</el-button
              >
            </div>
          </div>
        </div>
        </div>
      </div>
      </el-drawer>

      <el-drawer
        v-if="!isPropertyPanelVisible"
        v-model="editorDrawersVisible"
        direction="rtl"
        size="420px"
        :modal="false"
        modal-penetrable
        :lock-scroll="false"
        :show-close="false"
        :with-header="false"
        :close-on-click-modal="false"
        :close-on-press-escape="false"
        class="drawing-side-drawer drawing-right-drawer"
      >
      <div
        id="floor-info-panel"
        class="h-full  overflow-y-auto custom-scrollbar"
      >
        <div class="flex items-center justify-between mb-3">
          <h3 class="font-bold text-slate-800 text-sm">楼层信息</h3>
          <span class="text-[10px] text-slate-400">右侧展示</span>
        </div>
        <div v-if="selectedFloorInfo" class="space-y-3">
          <div class="rounded-lg bg-blue-50 border border-blue-100 p-3">
            <div class="text-xs font-semibold text-slate-700">
              {{ selectedFloorInfo.name || `F${selectedFloorInfo.level}` }}
            </div>
            <div class="text-[10px] text-slate-400">Level {{ selectedFloorInfo.level }}</div>
          </div>
          <div class="text-[11px] text-slate-400">
            点击左侧楼层详情或在3D中点击空间，右侧展示当前楼层名称。
          </div>
          <div>
            <label class="text-[10px] font-bold text-slate-400 uppercase mb-1 block"
              >楼层自定义 JSON</label
            >
            <el-input
              v-model="selectedFloorCustomData"
              type="textarea"
              :autosize="{ minRows: 3, maxRows: 8 }"
              size="small"
              placeholder="请输入 JSON"
              class="font-mono text-xs"
              @change="updateSelectedFloorCustomData"
            />
            <p v-if="floorCustomDataError" class="text-[10px] text-red-500 mt-1">
              {{ floorCustomDataError }}
            </p>
          </div>
          <div>
            <label class="text-[10px] font-bold text-slate-400 uppercase mb-1 block"
              >视角配置</label
            >
            <el-input
              :model-value="selectedFloorCameraJson"
              type="textarea"
              :autosize="{ minRows: 5, maxRows: 10 }"
              size="small"
              class="font-mono text-xs"
              disabled
            />
            <el-button
              type="primary"
              plain
              size="small"
              class="w-full mt-2"
              @click="applySelectedFloorCameraToAllFloors"
            >
              视角应用到所有楼层
            </el-button>
          </div>
          <div>
            <div class="flex items-center justify-between mb-1">
              <label class="text-[10px] font-bold text-slate-400 uppercase">设置透明度</label>
              <span class="text-[10px] text-slate-400">{{ Math.round(selectedFloorOpacity * 100) }}%</span>
            </div>
            <el-slider
              v-model="selectedFloorOpacity"
              :min="0.05"
              :max="1"
              :step="0.05"
              show-input
              size="small"
              @change="updateSelectedFloorOpacity"
            />
          </div>
          <div>
            <el-button
              type="primary"
              plain
              size="small"
              class="w-full"
              @click="applyDefaultViewToSelectedFloor"
            >
              使用默认视角
            </el-button>
          </div>
          <div>
            <el-button
              type="primary"
              plain
              size="small"
              class="w-full"
              @click="applyTopOrthographicViewToSelectedFloor"
            >
              正交俯视
            </el-button>
          </div>
          <div class="grid grid-cols-2 gap-2">
            <div
              v-for="item in topViewDirectionOptions"
              :key="item.key"
            >
              <el-button
                plain
                size="small"
                class="!ml-0"
                @click="applyTopOrthographicViewToSelectedFloor(item.angle)"
              >
                {{ item.label }}
              </el-button>
            </div>
          </div>
          <div>
            <el-button
              v-if="buildingId"
              type="primary"
              size="small"
              class="w-full"
              @click="goToFloorDetail"
            >
              跳转到楼层详情
            </el-button>
          </div>
          <div>
            <el-checkbox v-if="buildingId" v-model="showFloorDetailPanel" class="w-full">
              详情页显示右侧栏
            </el-checkbox>
          </div>
          <div>
            <el-checkbox
              v-if="buildingId && !viewerOnly"
              v-model="selectedFloorViewLocked"
              class="w-full"
              @change="updateSelectedFloorViewLocked"
            >
              楼层详情页禁止旋转（预览模式）
            </el-checkbox>
          </div>
          <div>
            <el-checkbox
              v-if="buildingId && !viewerOnly"
              v-model="selectedFloorEditViewLocked"
              class="w-full"
              @change="updateSelectedFloorEditViewLocked"
            >
              楼层详情页禁止旋转（编辑模式）
            </el-checkbox>
          </div>
          <div>
            <el-checkbox
              v-if="!tagsOnlyMode && !useExternalRoomNameLabels"
              v-model="selectedFloorShowAllRoomNameLabels"
              class="w-full"
              @change="updateRoomNameVisibility"
            >
              <span class="inline-block whitespace-normal break-words leading-4">
                本层全部显示空间名称（开启后忽略“单空间显示清单”）
              </span>
            </el-checkbox>
          </div>
          <div>
            <el-checkbox
              v-if="!viewerOnly && !tagsOnlyMode"
              v-model="spaceEditEnabled"
              class="w-full"
              @change="handleSpaceEditEnabledChange"
            >
              编辑空间
            </el-checkbox>
          </div>
          <div>
            <el-button type="primary" plain size="small" class="w-full" @click="clearSelection">
              返回全部
            </el-button>
          </div>
          <div class="tag-operation-panel mt-2 p-3">
            <div class="flex items-center justify-between mb-2">
              <span class="text-[10px] font-bold text-slate-400 uppercase">标注（{{ tagsOfSelectedFloor.length }}）</span>
              <div class="flex items-center gap-2">
                <el-popover placement="bottom-end" trigger="hover" :width="160">
                  <div class="flex flex-col items-stretch gap-1">
                    <el-button size="small" link type="primary" @click="setAllSelectedFloorTagNamesVisible(true)">
                      显示所有标注名称
                    </el-button>
                    <el-button size="small" link @click="setAllSelectedFloorTagNamesVisible(false)">
                      隐藏所有标注名称
                    </el-button>
                  </div>
                  <template #reference>
                    <el-button
                      size="small"
                      type="primary"
                      link
                      title="标注名称显示设置"
                      :disabled="!selectedFloorLevel || !canEditTags || !tagsOfSelectedFloor.length"
                    >
                      名称显隐
                    </el-button>
                  </template>
                </el-popover>
                <el-button
                  size="small"
                  type="danger"
                  link
                  @click="clearSelectedFloorTags"
                  :disabled="!selectedFloorLevel || !canEditTags || !tagsOfSelectedFloor.length"
                >
                  一键删除全部
                </el-button>
                <el-button
                  size="small"
                  type="primary"
                  link
                  @click="startAddTag"
                  :disabled="!selectedFloorLevel || !canEditTags"
                >
                  添加标注
                </el-button>
              </div>
            </div>
            <div v-if="canUseTagHighlight()" class="text-[11px] text-slate-400 leading-4 mb-2">
              选中标注后，按住 Alt 并在楼层上左键点击，可复制该标注到点击位置。
            </div>
            <div class="space-y-2">
              <div
                v-for="tag in tagsOfSelectedFloor"
                :key="tag.id"
                :ref="(el) => setTagPanelRef(tag.id, el)"
                class="tag-operation-card relative flex-col items-start  text-xs bg-slate-50 border border-slate-100 rounded-xl px-3 py-3 gap-3"
                :class="{
                  'is-active bg-red-50 border-[#8b0000] shadow-sm': activeTagId === tag.id,
                }"
                @click="handleTagPanelClick(tag)"
                @dblclick.stop="clearActiveTag(tag)"
              >
                <div class="flex-1 space-y-1">
                  <el-input
                    disabled
                    v-model="tag.id"
                    size="small"
                    placeholder="标注ID"
                    @blur="normalizeTagId(tag)"
                  />
                  <el-input
                    v-model="tag.label"
                    size="small"
                    placeholder="标注名称"
                  />
                  <el-select
                    v-model="tag.statusId"
                    size="small"
                    class="w-full"
                    placeholder="关联状态（决定颜色）"
                  >
                    <el-option
                      v-for="status in statusTypes"
                      :key="status.key"
                      :value="status.key"
                      :label="status.name"
                    >
                      <span class="flex items-center gap-2">
                        <span
                          class="inline-block w-2.5 h-2.5 rounded-full"
                          :style="{ backgroundColor: status.color }"
                        />
                        {{ status.name }}
                      </span>
                    </el-option>
                  </el-select>
                  <el-select
                    v-model="tag.groupId"
                    size="small"
                    class="w-full"
                    clearable
                    placeholder="分组（可选）"
                  >
                    <el-option
                      v-for="group in groupTypes"
                      :key="group.key"
                      :value="group.key"
                      :label="group.name"
                    />
                  </el-select>
                  <el-input
                    v-model="tag.customData"
                    size="small"
                    type="textarea"
                    :autosize="{ minRows: 2, maxRows: 4 }"
                    placeholder='自定义 JSON，如 {"alias":"1号主机"}'
                  />
                  <div>
                    <el-checkbox v-model="tag.showLabelName" size="small">
                      显示标注名称
                    </el-checkbox>
                  </div>
                  <div class="text-[10px] text-slate-500">
                    <span>锁定: </span>
                    <el-switch
                      v-model="tag.locked"
                      size="small"
                      :inactive-text="'可拖动'"
                      :active-text="'已锁定'"
                    />
                  </div>
                </div>
                <div class="flex-item">
                  <div>
                    <el-button
                      size="small"
                      link
                        @click="beginDragTag(tag, null, { force: true })"
                      :disabled="!canEditTags || tag.locked"
                    >
                      {{ tag.locked ? '解锁后拖动' : '拖动' }}
                    </el-button>
                  </div>
                  <div>
                    <el-button
                      size="small"
                      link
                      type="danger"
                      @click="removeTag(tag)"
                      :disabled="!canEditTags"
                      >删除</el-button
                    >
                  </div>
                </div>
              </div>
              <div v-if="!tagsOfSelectedFloor.length" class="text-[11px] text-slate-400">
                暂无标注
              </div>
            </div>
            <div v-if="addingTagMode" class="text-[11px] text-amber-600 mt-1">
              点击楼层平面放置标注…
            </div>
            <div v-if="draggingTag.id" class="text-[11px] text-amber-600 mt-1">
              正在拖动标注，点击楼层平面确定位置…
            </div>
            <div v-if="draggingRoomName.roomUuid" class="text-[11px] text-amber-600 mt-1">
              正在拖动空间名称，点击楼层平面确定位置…
            </div>
          </div>
        </div>
        <div v-else class="text-[11px] text-slate-400">尚未选择楼层。</div>
      </div>
      </el-drawer>

      <el-drawer
        v-if="!tagsOnlyMode && isPropertyPanelVisible"
        v-model="editorDrawersVisible"
        direction="rtl"
        size="384px"
        :modal="false"
        modal-penetrable
        :lock-scroll="false"
        :show-close="false"
        :with-header="false"
        :close-on-click-modal="false"
        :close-on-press-escape="false"
        class="drawing-side-drawer drawing-right-drawer"
      >
      <div
        id="property-panel"
        class="h-full p-6 overflow-y-auto custom-scrollbar"
      >
        <div class="flex justify-between items-center mb-6">
          <button
            class="font-bold text-slate-800 hover:text-blue-600 transition-colors"
            @click="toggleSelectedRoomHighlight"
          >
            对象属性{{ selectedRoomHighlightPinned ? '（高亮中）' : '（点此高亮）' }}
          </button>
          <button class="text-slate-400 hover:text-slate-600" @click="hidePropertyPanel">
            关闭
          </button>
        </div>
        <div class="space-y-5">
          <div>
            <label class="text-[10px] font-bold text-slate-400 uppercase mb-1 block"
              >空间设置</label
            >
            <el-input
              v-model="selectedRoomName"
              size="small"
              placeholder="请输入自定义空间名称"
              @change="updateSelectedRoomName"
            />
          </div>
          <div>
            <label class="text-[10px] font-bold text-slate-400 uppercase mb-1 block"
              >运行状态</label
            >
            <el-select
              v-model="selectedStatusId"
              size="small"
              class="w-full"
              @change="updateSelectedStatus"
            >
              <el-option
                v-for="status in statusTypes"
                :key="status.key"
                :value="status.key"
                :label="status.name"
              />
            </el-select>
          </div>
          <div>
            <label class="text-[10px] font-bold text-slate-400 uppercase mb-1 block">分组</label>
            <el-select
              v-model="selectedGroupId"
              size="small"
              class="w-full"
              @change="updateSelectedGroup"
            >
              <el-option
                v-for="group in groupTypes"
                :key="group.key"
                :value="group.key"
                :label="group.name"
              />
            </el-select>
          </div>
          <div>
            <label class="text-[10px] font-bold text-slate-400 uppercase mb-1 block"
              >空间厚度 (m)</label
            >
            <el-input-number
              v-model="selectedThickness"
              :min="0"
              :step="0.1"
              size="small"
              class="w-full"
              @change="updateSelectedThickness"
            />
          </div>
          <div>
            <label class="text-[10px] font-bold text-slate-400 uppercase mb-1 block"
              >自定义对象</label
            >
            <el-input
              v-model="selectedRoomData"
              type="textarea"
              :autosize="{ minRows: 4, maxRows: 10 }"
              size="small"
              placeholder="请输入 JSON"
              class="font-mono text-xs"
              @change="updateSelectedRoomData"
            />
            <p v-if="customDataError" class="text-[10px] text-red-500 mt-1">
              {{ customDataError }}
            </p>
          </div>
          <div>
            <label class="text-[10px] font-bold text-slate-400 uppercase mb-2 block"
              >标签显示</label
            >
            <div class="flex flex-col gap-2">
              <div>
                <el-checkbox v-model="selectedShowLabelName" @change="updateSelectedShowLabelName">
                  <span class="inline-block whitespace-normal break-words leading-4">
                    将该空间加入显示清单（本层未开启“全部显示”时生效）
                  </span>
                </el-checkbox>
              </div>
              <div>
                <el-checkbox
                  v-model="selectedRoomNameMovable"
                  @change="updateSelectedRoomNameMovable"
                >
                  允许拖动名称位置
                </el-checkbox>
              </div>
              <el-button
                size="small"
                plain
                @click="startDragSelectedRoomName"
                :disabled="!selectedRoomNameMovable || !selectedMesh"
              >
                拖动空间名称
              </el-button>
            </div>
          </div>
          <div class="p-4 bg-blue-50 rounded-xl flex items-center gap-3">
            <div
              class="w-10 h-10 bg-white rounded-full flex items-center justify-center text-blue-600 font-bold"
            >
              i
            </div>
            <div>
              <div class="text-[10px] text-blue-500 font-bold uppercase">层级位置</div>
              <div class="text-lg font-bold text-blue-700">{{ selectedFloorLabel }}</div>
            </div>
          </div>
        </div>
      </div>
      </el-drawer>
    </template>
    <div v-if="canRenderTags && selectedFloorLevel" class="absolute inset-0 pointer-events-none">
      <el-tooltip
        v-for="tag in visibleTagsOfSelectedFloor"
        :key="tag.id"
        :content="tagTooltipText(tag)"
        placement="top"
        effect="dark"
        :show-after="120"
        :disabled="!tagTooltipText(tag)"
      >
        <div
          class="pointer-events-auto select-none absolute flex items-center gap-1.5 px-3 py-1.5 rounded-full text-[11px] shadow-lg border bg-white/90 tag-visual-pill"
          :style="tagStyle(tag)"
          @pointerdown.stop.prevent="beginDragTag(tag, $event)"
          @click.stop="handleTagClick(tag)"
          @dblclick.stop="clearActiveTag(tag)"
        >
          <span
            class="inline-block w-2 h-2 rounded-full flex-none"
            :style="{ backgroundColor: getTagColor(tag) }"
          />
          <span v-if="tag.showLabelName" class="font-semibold leading-none whitespace-nowrap">{{
            tagDisplayText(tag)
          }}</span>

          <!-- 选中高亮环 -->
          <div
            v-if="activeTagId === tag.id"
            class="absolute inset-0 rounded-[12px] border border-[#8b0000] shadow-[0_0_0_2px_rgba(139,0,0,0.22)] pointer-events-none"
          ></div>
        </div>
      </el-tooltip>
    </div>
    <div v-if="canRenderRoomNameOverlay" class="absolute inset-0 pointer-events-none">
      <div
        v-for="item in roomNameScreens"
        :key="item.id"
        class="absolute px-3 py-1.5 rounded-lg border border-white/90 bg-[#A4D3FF] text-[#282A2E] text-[11px] shadow-lg whitespace-nowrap"
        :class="
          item.highlighted
            ? 'ring-2 ring-amber-300 border-amber-300 bg-amber-500/85 shadow-amber-200'
            : ''
        "
        :style="roomNameOverlayStyle(item)"
      >
        <div class="font-semibold leading-none">{{ item.text }}</div>
        <div v-if="item.subText" class="text-[10px] mt-0.5 leading-none text-[#282A2E]/90">
          {{ item.subText }}
        </div>
      </div>
    </div>
  </div>
  <el-dialog v-if="!viewerOnly" v-model="dialogVisible" :title="dialogTitle" width="420px">
    <div class="text-sm text-slate-700 whitespace-pre-line">{{ dialogMessage }}</div>
    <template #footer>
      <el-button type="primary" @click="dialogVisible = false">确定</el-button>
    </template>
  </el-dialog>

  <el-dialog v-if="!viewerOnly" v-model="jsonUploadVisible" title="导入 JSON" width="420px">
    <el-form label-position="top">
      <el-form-item label="选择 JSON 文件">
        <input
          ref="jsonInput"
          type="file"
          accept="application/json,.json"
          @change="handleJsonUpload"
        />
      </el-form-item>
      <div v-if="jsonSelectedFileName" class="text-xs text-slate-500">
        已选择：{{ jsonSelectedFileName }}
      </div>
    </el-form>
    <template #footer>
      <div>
        <el-button @click="jsonUploadVisible = false">取消</el-button>
      </div>
      <div>
        <el-button type="primary" @click="confirmJsonUpload">导入</el-button>
      </div>
    </template>
  </el-dialog>

  <el-dialog v-if="!viewerOnly" v-model="copyFloorVisible" title="复制楼层" width="460px">
    <el-form label-position="top">
      <el-form-item label="源楼层">
        <div class="text-sm text-slate-700">F{{ copyFloorSourceLevel || '-' }}</div>
      </el-form-item>
      <el-form-item label="目标楼层号（可多个）">
        <el-input
          v-model="copyFloorInput"
          type="textarea"
          :rows="3"
          placeholder="例如：6,7,8 或 10 11 12"
        />
      </el-form-item>
      <div class="text-xs text-slate-500">
        仅支持正整数，且不能与现有楼层重复（当前已存在：{{ existingFloorLevelsText }}）
      </div>
      <div v-if="copyFloorError" class="text-xs text-red-500 mt-2">{{ copyFloorError }}</div>
    </el-form>
    <template #footer>
      <div>
        <el-button @click="copyFloorVisible = false">取消</el-button>
      </div>
      <div>
        <el-button type="primary" @click="confirmCopyFloor">保存</el-button>
      </div>
    </template>
  </el-dialog>

  <el-dialog v-if="!viewerOnly" v-model="copyTagsVisible" title="复制标注数据" width="460px">
    <el-form label-position="top">
      <el-form-item label="源楼层">
        <div class="text-sm text-slate-700">F{{ copyTagsSourceLevel || '-' }}</div>
      </el-form-item>
      <el-form-item label="目标楼层（可多选）" required>
        <el-select
          v-model="copyTagsTargetLevels"
          multiple
          collapse-tags
          collapse-tags-tooltip
          class="w-full"
          placeholder="请选择目标楼层"
        >
          <el-option
            v-for="floor in copyTagsTargetOptions"
            :key="floor.level"
            :label="getCopyTagsFloorLabel(floor)"
            :value="floor.level"
          />
        </el-select>
      </el-form-item>
      <div class="text-xs text-slate-500">
        目标楼层原有的空间覆盖与标注数据会先清空，再复制源楼层的自定义 JSON、空间覆盖与标注。
      </div>
      <div v-if="copyTagsError" class="text-xs text-red-500 mt-2">
        {{ copyTagsError }}
      </div>
    </el-form>
    <template #footer>
      <div>
        <el-button @click="copyTagsVisible = false">取消</el-button>
      </div>
      <div>
        <el-button type="primary" :loading="copyTagsLoading" @click="confirmCopyTags">确定</el-button>
      </div>
    </template>
  </el-dialog>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue';
import { onBeforeRouteLeave, useRouter } from 'vue-router';
import * as THREE from 'three';
import { v4 as uuidv4 } from 'uuid';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';
import { ElMessage, ElMessageBox } from 'element-plus';
import {
  DEFAULT_FLOOR_CAMERA_SOURCE_LEVEL,
  DEFAULT_FLOOR_CAMERA_STATE,
} from '@/components/drawing/floorCameraDefaults';
import { listTemplates } from '@/api/templates';
import { getBuilding, updateBuildingConfig } from '@/api/buildings';
import { uploadConfigJson, getConfig } from '@/api/configs';
import { loadBaseConfig } from '@/stores/baseConfig';

// ============================================================
// FloorConfigurator 核心职责说明
// ============================================================
//
// 这个组件是“楼宇平面图 -> 3D 可交互模型”的主入口，负责三件核心事情：
//
// 1) 读取模板数据
//    - 前端通过 `listTemplates()`（@/api/templates）请求模板列表
//    - 后端返回的不是原始 SVG 文本，而是已经解析好的 rooms 数据
//      （[{id, name, groupId, groupName, rooms: [{id, points, holes}]}]）
//
// 2) 把二维轮廓转成 3D 模型
//    - `buildShape(room)`：points/holes -> THREE.Shape
//    - `createBuilding()`：THREE.Shape -> ExtrudeGeometry -> Mesh
//    - 再按楼层把每层模型沿 Y 轴抬高，拼成整栋楼
//
// 3) 提供交互
//    - 楼层选择 / 房间选中 / 状态与分组覆盖
//    - 自定义标注（tag）的放置、拖拽、锁定与状态着色
//    - 相机视角保存与恢复
//
// 数据链路：
// SVG 文件 -> （模板管理页解析为 rooms(points/holes) 并存入后端）
//         -> listTemplates() 读取 -> buildShape(room)
//         -> ExtrudeGeometry 挤出 -> Three.js Mesh -> 楼层堆叠
//
// 标注（tag）语义：纯自定义标注，不绑定任何真实设备。
// 保留字段：id / label / statusId（关联状态定义，决定颜色）/ groupId /
// customData（自定义 JSON 字符串）/ locked / position {x,y,z}。
//
// ------------------------------------------------------------
// 阅读入口索引（建议按下面顺序跳读）
// ------------------------------------------------------------
// 1) 模板数据是怎么进来的
//    - `loadTemplatesFromApi()`：读取后端返回的模板 rooms 数据
//
// 2) 二维房间轮廓怎么转成 Three.js 形状
//    - `buildShape(room)`：points/holes -> THREE.Shape
//
// 3) 怎么把 Shape 变成立体楼层/房间
//    - `createBuilding()`：Shape -> ExtrudeGeometry -> Mesh -> 楼层堆叠
//    - `buildRoomLabelTexture()` / `createRoomLabelMesh()`：文本标签转贴图/平面
//
// 4) 标注系统从哪里看
//    - `ensureTagList(level)` / `placeTagAt(point)`
//    - `updateTagScreens()` / `handleTagClick(tag)`
//
// 5) 视角保存/恢复从哪里看
//    - `captureCurrentCameraState()` / `applyCameraState(state)`
//    - `focusOnFloorLevel(level, options)`
//    - `buildConfigPayload()` / `applyConfig(data)`
//
// 6) 楼层/房间交互从哪里看
//    - `selectFloorByLevel(level, options)` / `showPropertyPanel(mesh)`
//    - `onPointerDown(event)`
//
// ------------------------------------------------------------
// 函数导航目录（前端）
// ------------------------------------------------------------
// [模板与配置]
// - `loadTemplatesFromApi()`：读取模板列表（核心输入：rooms）
// - `loadBuildingConfig()`：读取大楼配置
// - `applyConfig(data)`：把后端配置恢复到当前编辑器状态
// - `buildConfigPayload()`：把当前编辑器状态序列化为可保存配置
//
// [2D -> 3D 建模]
// - `buildShape(room)`：二维点集 -> THREE.Shape
// - `createBuilding()`：模板/楼层数据 -> Three.js 场景
//
// [楼层与房间交互]
// - `selectFloorByLevel(level, options)`：切换选中楼层
// - `showPropertyPanel(mesh)`：展示房间属性面板
// - `clearSelection()`：返回整楼视图
// - `onPointerDown(event)`：点击拾取入口
//
// [标注系统]
// - `ensureTagList(level)`：获取/初始化楼层标注数组
// - `placeTagAt(point)`：在楼层上放置标注
// - `updateTagScreens()`：3D 标注坐标 -> 屏幕坐标
// - `handleTagClick(tag)`：点击标注激活选中态
//
// [视角系统]
// - `captureCurrentCameraState()`：读取当前相机状态
// - `applyCameraState(state)`：恢复相机状态
// - `focusOnFloorLevel(level, options)`：聚焦某层
// - `restoreGlobalCameraState()`：恢复整楼视角

const props = defineProps({
  allowImport: {
    type: Boolean,
    default: false,
  },
  startEmpty: {
    type: Boolean,
    default: false,
  },
  buildingId: {
    type: String,
    default: '',
  },
  viewerOnly: {
    type: Boolean,
    default: false,
  },
  initialFloorLevel: {
    type: [Number, String],
    default: null,
  },
  enableTagEdit: {
    type: Boolean,
    default: false,
  },
  enableTagHighlight: {
    type: Boolean,
    default: false,
  },
  defaultFloorViewLocked: {
    type: Boolean,
    default: false,
  },
  // 当页面是“整楼视角”时启用：默认不在全楼范围展示空间名，避免标签过密。
  // 但编辑态选中某层后可按全局开关显示该层全部空间名。
  // 典型场景：EditorView / BuildingViewerView。
  forceHideRoomNameLabels: {
    type: Boolean,
    default: false,
  },
  // 外部接管“空间名称显示”开关（例如楼层详情页右上角的单一控制）。
  // 开启后组件内部不再展示“显示空间名称”复选框，改由 externalRoomNameLabelsVisible 驱动。
  useExternalRoomNameLabels: {
    type: Boolean,
    default: false,
  },
  externalRoomNameLabelsVisible: {
    type: Boolean,
    default: true,
  },
  // 在只读模式下也渲染楼层标注（仅显示/点击，不开放拖拽编辑）。
  showReadonlyTags: {
    type: Boolean,
    default: false,
  },
  // 兼容旧 prop：只读模式下独立控制“传感器类标注”显示。
  // 迁移后标注已不区分设备类型，该开关与 showReadonlyTags 等效。
  showReadonlySensors: {
    type: Boolean,
    default: true,
  },
  // 视角锁定：true 时禁用画布交互（旋转/缩放/平移/点击选中），用于只读预览页。
  viewLocked: {
    type: Boolean,
    default: false,
  },
  // 左侧面板顶部"返回"按钮的目标路由路径，不传则不显示。
  backRoute: {
    type: String,
    default: '',
  },
});

const canvasContainer = ref(null);
const jsonInput = ref(null);
const router = useRouter();
const dialogVisible = ref(false);
const dialogMessage = ref('');
const dialogTitle = ref('提示');
const jsonUploadVisible = ref(false);
const jsonSelectedFile = ref(null);
const jsonSelectedFileName = ref('');
const buildingName = ref('');
const savedConfigSnapshot = ref('');
const unsavedTrackingReady = ref(false);
let templatesLoadedFromApi = false;

// 与原项目语义一致的空值判断（非 null/undefined/''）。
function isNotEmpty(value) {
  return value !== null && value !== undefined && value !== '';
}

// 基础配置来自全局“基础配置”页面，作为新建大楼/楼层的默认值。
const baseDefaults = loadBaseConfig();

// 状态 / 分组的引用数据会被写入房间与覆盖数据，修改时请保持 key 唯一。
const statusTypes = ref(baseDefaults.statuses.map(s => ({ ...s })));

const groupTypes = ref(baseDefaults.groups.map(g => ({ ...g })));

const templates = reactive(
  props.startEmpty
    ? {}
    : {
        default: {
          name: '默认标准层',
          groupId: 'ungrouped',
          groupName: '未分组',
          rooms: [
            {
              id: 'room-1',
              points: [
                [-10, -10],
                [10, -10],
                [10, 10],
                [-10, 10],
              ],
              holes: [],
            },
            {
              id: 'hall-1',
              points: [
                [-15, -10],
                [-11, -10],
                [-11, 5],
                [-15, 5],
              ],
              holes: [],
            },
          ],
        },
      }
);

const floorCount = ref(baseDefaults.floorCount ?? (props.startEmpty ? 0 : 5));
const floorGap = ref(baseDefaults.floorGap ?? 8);
const floorThickness = ref(baseDefaults.floorThickness ?? 3.5);
const roomOpacity = ref(baseDefaults.roomOpacity ?? 1);
const viewScale = ref(baseDefaults.viewScale ?? 1);
// 楼层图纸配置：floor.level 是图纸内部序号（用于模型高度、标注/相机数据索引），
// 不是业务意义上的真实楼层号。
const floors = ref([]);
const overrides = reactive({});
// 视角存储：
// - globalCameraState：整楼视角（未选中楼层时）
// - floorCameraStates：每个图纸楼层独立视角（key=图纸内部序号 level）
// 这样“整楼视角”和“楼层视角”可分别保存，互不覆盖。
const globalCameraState = ref(null);
const floorCameraStates = reactive({});

const selectedFloorLevel = ref(null);
const selectedMesh = ref(null);
const selectedTemplateRoomId = ref(null);
const selectedStatusId = ref('normal');
const selectedGroupId = ref('group-a');
const isPropertyPanelVisible = ref(false);
const selectedRoomName = ref('');
const selectedRoomData = ref('');
const customDataError = ref('');
const selectedFloorCustomData = ref('');
const selectedFloorCameraJson = ref('');
const selectedFloorOpacity = ref(1);
const selectedFloorViewLocked = ref(false);
const selectedFloorEditViewLocked = ref(false);
const editorDrawersVisible = ref(true);
const spaceEditEnabled = ref(false);
const floorCustomDataError = ref('');
const showFloorDetailPanel = ref(true);
const activeTagId = ref('');
const tagPanelRefs = reactive({});
const showRoomNameLabels = ref(!(props.viewerOnly && !props.enableTagEdit));
const forceHideRoomNameLabels = computed(() => props.forceHideRoomNameLabels);
const useExternalRoomNameLabels = computed(() => props.useExternalRoomNameLabels);
const effectiveShowRoomNameLabels = computed(() =>
  useExternalRoomNameLabels.value ? props.externalRoomNameLabelsVisible : showRoomNameLabels.value
);
const useScreenSpaceRoomNameLabels = computed(() => props.viewerOnly);
const canRenderRoomNameOverlay = computed(
  () => useScreenSpaceRoomNameLabels.value && selectedFloorLevel.value !== null
);
const useBillboardRoomLabels = computed(() => props.viewerOnly);
const selectedShowLabelName = ref(true);
const selectedRoomNameMovable = ref(false);
const selectedRoomHighlightPinned = ref(false);
const selectedThickness = ref(0.5);
// 标注：按楼层分组存储 3D 坐标；tagScreens 缓存投影到屏幕的 2D 位置。
const tagsByFloor = reactive({});
const tagScreens = reactive({}); // { id: {x,y,visible} }
const roomNameScreens = ref([]);
const addingTagMode = ref(false);
const draggingTag = reactive({
  id: '',
  floor: null,
  pointerId: null,
  startX: 0,
  startY: 0,
  moved: false,
  force: false,
});
const draggingRoomName = reactive({ roomUuid: '', floor: null });
const copyFloorVisible = ref(false);
const copyFloorSourceLevel = ref(null);
const copyFloorInput = ref('');
const copyFloorError = ref('');
const copyTagsVisible = ref(false);
const copyTagsSourceLevel = ref(null);
const copyTagsTargetLevels = ref([]);
const copyTagsError = ref('');
const copyTagsLoading = ref(false);
const initialFloorApplied = ref(false);

const floorsDesc = computed(() => [...floors.value].sort((a, b) => b.level - a.level));
const copyTagsTargetOptions = computed(() => {
  const sourceLevel = Number(copyTagsSourceLevel.value);
  return floorsDesc.value.filter(floor => !isSameFloorLevel(floor.level, sourceLevel));
});

function getCopyTagsFloorLabel(floor) {
  const level = Number(floor?.level);
  const floorCode = Number.isFinite(level) ? `F${level}` : 'F-';
  const customName = String(floor?.name || '').trim();
  return `${floorCode} (${customName || floorCode})`;
}

const existingFloorLevelsText = computed(() =>
  floorsDesc.value.length
    ? floorsDesc.value
        .map(floor => Number(floor.level))
        .filter(level => Number.isFinite(level))
        .sort((a, b) => a - b)
        .join('、')
    : '-'
);
const floorTemplateSignature = computed(() =>
  floors.value.map(floor => `${floor.level}:${floor.templateId || ''}`).join('|')
);
const templateCascaderProps = {
  value: 'value',
  label: 'label',
  children: 'children',
  emitPath: false,
  checkStrictly: false,
};

const templateCascaderOptions = computed(() => {
  const groups = new Map();
  Object.entries(templates).forEach(([id, tpl]) => {
    const groupId = tpl.groupId || 'ungrouped';
    const groupName = tpl.groupName || '未分组';
    if (!groups.has(groupId)) {
      groups.set(groupId, { value: groupId, label: groupName, children: [] });
    }
    groups.get(groupId).children.push({ value: id, label: tpl.name || id });
  });
  return Array.from(groups.values()).map(g => ({
    ...g,
    children: g.children.sort((a, b) => a.label.localeCompare(b.label)),
  }));
});
const selectedFloorLabel = computed(() => {
  if (!selectedFloorLevel.value) return '-';
  const floor = floors.value.find(item => item.level === selectedFloorLevel.value);
  if (!floor) return `Level ${selectedFloorLevel.value}`;
  return `${floor.name || `F${floor.level}`} (Level ${floor.level})`;
});
const selectedFloorInfo = computed(
  () => floors.value.find(item => item.level === selectedFloorLevel.value) || null
);
function getFloorShowAllRoomNameLabels(level) {
  const floor = floors.value.find(item => isSameFloorLevel(item.level, level));
  if (!floor) return false;
  if (typeof floor.showAllRoomNameLabels === 'boolean') return floor.showAllRoomNameLabels;
  // 兼容历史数据：楼层级字段缺失时回退到旧的全局字段。
  return Boolean(showRoomNameLabels.value);
}

const selectedFloorShowAllRoomNameLabels = computed({
  get() {
    if (!selectedFloorInfo.value) return true;
    return getFloorShowAllRoomNameLabels(selectedFloorInfo.value.level);
  },
  set(value) {
    if (!selectedFloorInfo.value) return;
    const floor = floors.value.find(item =>
      isSameFloorLevel(item.level, selectedFloorInfo.value.level)
    );
    if (!floor) return;
    floor.showAllRoomNameLabels = Boolean(value);
  },
});
const tagsOfSelectedFloor = computed(() => {
  if (!selectedFloorLevel.value) return [];
  return tagsByFloor[selectedFloorLevel.value] || [];
});
const canEditTags = computed(() => !props.viewerOnly || props.enableTagEdit);
const canRenderTags = computed(() => {
  if (canEditTags.value) return true;
  return props.showReadonlyTags || props.showReadonlySensors;
});
const visibleTagsOfSelectedFloor = computed(() => {
  const list = tagsOfSelectedFloor.value;
  if (canEditTags.value) return list;
  return props.showReadonlyTags || props.showReadonlySensors ? list : [];
});
const tagsOnlyMode = computed(() => props.viewerOnly && props.enableTagEdit);

let scene;
let camera;
let renderer;
let controls;
let raycaster;
let mouse;
let isProgrammaticCameraUpdate = false;
let suppressCameraStateWriteUntil = 0;
let animationId;
let containerResizeObserver = null;
const rooms = [];
const floorGroups = [];
const roomLabelEntries = new Map();
const ROOM_LABEL_SCALE = 28;
const tempLabelCameraQuaternion = new THREE.Quaternion();
const tempLabelParentQuaternion = new THREE.Quaternion();
const tempRoomNameCenter = new THREE.Vector3();
const tempRoomNameTop = new THREE.Vector3();
const defaultTemplate = {
  name: '默认标准层',
  rooms: [
    {
      id: 'room-1',
      points: [
        [-10, -10],
        [10, -10],
        [10, 10],
        [-10, 10],
      ],
      holes: [],
    },
    {
      id: 'hall-1',
      points: [
        [-15, -10],
        [-11, -10],
        [-11, 5],
        [-15, 5],
      ],
      holes: [],
    },
  ],
};
const topViewDirectionOptions = [
  { key: 'north', label: '0° 朝上（北）', angle: 0 },
  { key: 'east', label: '90° 朝右（东）', angle: 90 },
  { key: 'south', label: '180° 朝下（南）', angle: 180 },
  { key: 'west', label: '270° 朝左（西）', angle: 270 },
];

function applyViewLockState() {
  const locked = Boolean(
    props.viewLocked ||
      (props.viewerOnly
        ? selectedFloorInfo.value?.viewLocked
        : selectedFloorInfo.value?.editViewLocked)
  );
  if (controls) {
    // 锁定时仅禁用旋转，保留右键拖动画布平移、滚轮缩放与画布点击交互。
    controls.enabled = true;
    controls.enableRotate = !locked;
    controls.enablePan = true;
    controls.enableZoom = true;
  }
}

function setControlsDragGuard(disabled) {
  if (!controls) return;
  if (disabled) {
    controls.enabled = false;
    return;
  }
  applyViewLockState();
}

function defaultTemplateId() {
  const keys = Object.keys(templates);
  if (keys.length) return keys[0];
  return props.startEmpty ? '' : 'default';
}

function resolveFloorViewLocked(level) {
  const floor = floors.value.find(item => item.level === level);
  if (!floor) return Boolean(props.defaultFloorViewLocked);
  if (floor.viewLocked === undefined || floor.viewLocked === null) {
    return Boolean(props.defaultFloorViewLocked);
  }
  return Boolean(floor.viewLocked);
}

function resolveFloorEditViewLocked(level) {
  const floor = floors.value.find(item => item.level === level);
  return Boolean(floor?.editViewLocked);
}

function ensureDefaultTemplate() {
  if (props.startEmpty) return;
  if (!templates.default) {
    templates.default = JSON.parse(JSON.stringify(defaultTemplate));
  }
}

function normalizeFloorGap(val) {
  const num = Number(val);
  if (!Number.isFinite(num)) return 8;
  return Math.max(4, num);
}

function normalizeFloorThickness(val) {
  const num = Number(val);
  if (!Number.isFinite(num)) return 3.5;
  return Math.max(0, num);
}

function normalizeOpacity(val, fallback = roomOpacity.value) {
  const num = Number(val);
  const base = Number.isFinite(num) ? num : Number(fallback);
  if (!Number.isFinite(base)) return 1;
  return Math.min(1, Math.max(0.05, base));
}

function openJsonUploadDialog() {
  jsonSelectedFile.value = null;
  jsonSelectedFileName.value = '';
  jsonUploadVisible.value = true;
}

function mergeLegacyTemplates(legacyTemplates) {
  if (!legacyTemplates || typeof legacyTemplates !== 'object') return;
  Object.entries(legacyTemplates).forEach(([key, template]) => {
    if (!key || templates[key] || !template || !Array.isArray(template.rooms)) return;
    const safeRooms = template.rooms.map((room, index) => ({
      id: room.id || `room-${index + 1}`,
      points: Array.isArray(room.points) ? room.points : [],
      holes: Array.isArray(room.holes) ? room.holes : [],
    }));
    templates[key] = {
      name: template.name || key,
      rooms: safeRooms,
      groupId: template.groupId || 'ungrouped',
      groupName: template.groupName || '未分组',
    };
  });
}

// 【入口 / 模板】读取后端模板列表，并把 rooms 数据放进本地 templates。
async function loadTemplatesFromApi(options = {}) {
  const { force = false } = options;
  try {
    if (force || !templatesLoadedFromApi) {
      const list = await listTemplates();
      // 这里读到的是“后端已经解析好的 SVG 模板结果”。
      // 关键点：本组件不直接读取/解析原始 SVG 文本，而是消费后端返回的 rooms 数据：
      // - points: 房间外轮廓的二维点集
      // - holes:  房间内部洞口/镂空区域
      // 这些数据就是后续生成 Three.js Shape / Geometry 的输入。
      (Array.isArray(list) ? list : []).forEach(item => {
        templates[item.id] = {
          name: item.name || item.id,
          rooms: Array.isArray(item.rooms) ? item.rooms : [],
          groupId: item.groupId || 'ungrouped',
          groupName: item.groupName || '未分组',
        };
      });
      templatesLoadedFromApi = true;
    }
    if (floors.value.length > 0) {
      createBuilding();
    }
  } catch (error) {
    // Ignore template loading errors to avoid blocking UI.
  }
}

// 【入口 / 配置】读取当前大楼已保存配置，并恢复到编辑器状态。
async function loadBuildingConfig() {
  if (!props.buildingId) return;
  try {
    const building = await getBuilding(props.buildingId);
    if (isNotEmpty(building?.name)) {
      buildingName.value = building.name;
    }
    if (building && building.config) {
      applyConfig(building.config);
      // 确保楼体在配置恢复后重建；模板数据以全局模板接口为准。
      await loadTemplatesFromApi();
    }
  } catch (error) {
    // ignore
  }
}

async function uploadJsonConfig(file) {
  const form = new FormData();
  form.append('file', file);
  return uploadConfigJson(form);
}

async function fetchConfigById(id) {
  const data = await getConfig(id);
  return data?.config ?? null;
}

function syncFloors(count) {
  const minCount = props.startEmpty ? 0 : 1;
  const safeCount = Math.max(minCount, Number(count) || 0);
  const next = [];
  for (let i = 1; i <= safeCount; i += 1) {
    const existing = floors.value.find(floor => floor.level === i);
    const templateId = existing ? existing.templateId : '';
    next.push({
      level: i,
      templateId,
      name: existing?.name || `F${i}`,
      thickness: normalizeFloorThickness(floorThickness.value),
      opacity:
        existing?.opacity !== undefined
          ? normalizeOpacity(existing.opacity)
          : normalizeOpacity(roomOpacity.value),
      showAllRoomNameLabels:
        typeof existing?.showAllRoomNameLabels === 'boolean'
          ? existing.showAllRoomNameLabels
          : false,
      viewLocked:
        typeof existing?.viewLocked === 'boolean'
          ? existing.viewLocked
          : Boolean(props.defaultFloorViewLocked),
      editViewLocked: Boolean(existing?.editViewLocked),
      customData: typeof existing?.customData === 'string' ? existing.customData : '',
    });
  }
  floors.value = next;
  Object.keys(overrides).forEach(level => {
    if (Number(level) > safeCount) {
      delete overrides[level];
    }
  });
  Object.keys(tagsByFloor).forEach(level => {
    if (Number(level) > safeCount) {
      delete tagsByFloor[level];
    }
  });
  Object.keys(floorCameraStates).forEach(level => {
    if (Number(level) > safeCount) {
      delete floorCameraStates[level];
    }
  });
  if (selectedFloorLevel.value && selectedFloorLevel.value > safeCount) {
    selectedFloorLevel.value = null;
    hidePropertyPanel();
  }
  floorCount.value = floors.value.length;
  // [默认楼层视角] 初始化缺失楼层视角，保证新建楼层/新建大楼有统一默认视角与缩放。
  ensureAllFloorsHaveCameraStates();
}

function getNextFloorLevel() {
  if (!floors.value.length) return 1;
  return Math.max(...floors.value.map(floor => Number(floor.level) || 0)) + 1;
}

function hasFloorLevel(level) {
  const numericLevel = Number(level);
  if (!Number.isFinite(numericLevel) || numericLevel <= 0) return false;
  return floors.value.some(floor => Number(floor.level) === numericLevel);
}

function createFloorAtLevel(level) {
  const numericLevel = Number(level);
  if (!Number.isFinite(numericLevel) || numericLevel <= 0) {
    showDialog('楼层号不合法');
    return false;
  }
  if (hasFloorLevel(numericLevel)) {
    showDialog(`F${numericLevel} 已存在，楼层不能重复`);
    return false;
  }
  const templateId = '';
  floors.value.push({
    level: numericLevel,
    templateId,
    name: `F${numericLevel}`,
    thickness: normalizeFloorThickness(floorThickness.value),
    opacity: normalizeOpacity(roomOpacity.value),
    showAllRoomNameLabels: false,
    viewLocked: Boolean(props.defaultFloorViewLocked),
    editViewLocked: false,
    customData: '',
  });
  floors.value.sort((a, b) => Number(a.level) - Number(b.level));
  floorCount.value = floors.value.length;
  ensureDefaultFloorCameraState(numericLevel, { overwrite: true });
  return true;
}

function addFloor() {
  // 新增只追加到“当前最大楼层+1”，避免插入导致已有楼层 level 重排。
  createFloorAtLevel(getNextFloorLevel());
  // 不直接调用 createBuilding：由 floorTemplateSignature 统一触发重建，
  // 保持“新增/删除/改模板”共用同一套重建路径，避免双重渲染。
}

function remapFloorIndexedData(levelMapper) {
  const nextOverrides = {};
  Object.entries(overrides).forEach(([key, value]) => {
    const nextLevel = levelMapper(Number(key));
    if (Number.isFinite(nextLevel)) nextOverrides[nextLevel] = value;
  });
  Object.keys(overrides).forEach(key => delete overrides[key]);
  Object.assign(overrides, nextOverrides);

  const nextTags = {};
  Object.entries(tagsByFloor).forEach(([key, tags]) => {
    const oldLevel = Number(key);
    const nextLevel = levelMapper(oldLevel);
    if (!Number.isFinite(nextLevel)) return;
    nextTags[nextLevel] = (Array.isArray(tags) ? tags : []).map(tag => ({
      ...tag,
      position: shiftTagPositionForLevel(tag.position, oldLevel, nextLevel),
    }));
  });
  Object.keys(tagsByFloor).forEach(key => delete tagsByFloor[key]);
  Object.assign(tagsByFloor, nextTags);

  const nextCameras = {};
  Object.entries(floorCameraStates).forEach(([key, value]) => {
    const nextLevel = levelMapper(Number(key));
    if (Number.isFinite(nextLevel)) nextCameras[String(nextLevel)] = value;
  });
  Object.keys(floorCameraStates).forEach(key => delete floorCameraStates[key]);
  Object.assign(floorCameraStates, nextCameras);
}

function insertFloorWithShift(level, direction) {
  const numericLevel = Number(level);
  if (!Number.isFinite(numericLevel) || numericLevel <= 0) return;
  const insertedLevel = direction === 'up' ? numericLevel + 1 : numericLevel;
  const levelMapper = oldLevel => {
    return oldLevel >= insertedLevel ? oldLevel + 1 : oldLevel;
  };
  floors.value.forEach(floor => {
    const oldLevel = Number(floor.level);
    floor.level = levelMapper(oldLevel);
  });
  remapFloorIndexedData(levelMapper);
  createFloorAtLevel(insertedLevel);
  if (selectedFloorLevel.value !== null) {
    selectedFloorLevel.value = levelMapper(Number(selectedFloorLevel.value));
  }
}

function insertFloorUp(level) {
  const numericLevel = Number(level);
  insertFloorWithShift(numericLevel, 'up');
}

function insertFloorDown(level) {
  const numericLevel = Number(level);
  if (!Number.isFinite(numericLevel) || numericLevel <= 0) {
    showDialog('楼层号无效，无法向下插入');
    return;
  }
  insertFloorWithShift(numericLevel, 'down');
}

async function removeFloor(level) {
  const floor = floors.value.find(item => isSameFloorLevel(item.level, level));
  if (!floor) return;
  if (!props.startEmpty && floors.value.length <= 1) {
    showDialog('至少保留一层楼');
    return;
  }
  try {
    await ElMessageBox.confirm(
      `确认删除楼层 F${floor.level} 吗？删除后无法恢复。`,
      '删除楼层确认',
      {
        type: 'warning',
        confirmButtonText: '删除',
        cancelButtonText: '取消',
      }
    );
  } catch {
    return;
  }

  floors.value = floors.value.filter(item => !isSameFloorLevel(item.level, level));
  // 删除楼层时同步清理该层关联覆盖数据与标注，避免脏数据残留。
  delete overrides[level];
  delete tagsByFloor[level];
  delete floorCameraStates[String(Number(level))];

  if (isSameFloorLevel(selectedFloorLevel.value, level)) {
    clearSelection();
  }
  floorCount.value = floors.value.length;
}

function openCopyFloorDialog(level) {
  const numericLevel = Number(level);
  if (!Number.isFinite(numericLevel) || numericLevel <= 0) return;
  copyFloorSourceLevel.value = numericLevel;
  copyFloorInput.value = '';
  copyFloorError.value = '';
  copyFloorVisible.value = true;
}

function openCopyTagsDialog(level) {
  const numericLevel = Number(level);
  if (!Number.isFinite(numericLevel) || numericLevel <= 0) return;
  copyTagsSourceLevel.value = numericLevel;
  copyTagsTargetLevels.value = [];
  copyTagsError.value = '';
  copyTagsVisible.value = true;
}

function parseCopyTargetLevels(input) {
  const sourceLevel = Number(copyFloorSourceLevel.value);
  const text = String(input || '').trim();
  if (!text) return { error: '请输入目标楼层号' };

  const tokens = text.split(/[,\s，、;；]+/).filter(Boolean);
  if (!tokens.length) return { error: '请输入目标楼层号' };

  const next = [];
  const seen = new Set();
  const existing = new Set(
    floors.value
      .map(floor => Number(floor.level))
      .filter(level => Number.isFinite(level) && level > 0)
  );

  for (const token of tokens) {
    if (!/^\d+$/.test(token)) {
      return { error: `输入项「${token}」不是合法正整数` };
    }
    const level = Number(token);
    if (level <= 0) {
      return { error: `楼层号「${token}」必须大于 0` };
    }
    if (level === sourceLevel) {
      return { error: `目标楼层不能包含源楼层 F${sourceLevel}` };
    }
    if (existing.has(level)) {
      return { error: `F${level} 已存在，请输入未占用楼层号` };
    }
    if (seen.has(level)) {
      return { error: `目标楼层号重复：F${level}` };
    }
    seen.add(level);
    next.push(level);
  }

  return { levels: next.sort((a, b) => a - b) };
}

function shiftTagPositionForLevel(position, sourceLevel, targetLevel) {
  const sourceY = getFloorHeight(sourceLevel);
  const targetY = getFloorHeight(targetLevel);
  const deltaY = targetY - sourceY;
  return {
    x: Number(position?.x) || 0,
    y: (Number(position?.y) || 0) + deltaY,
    z: Number(position?.z) || 0,
  };
}

function copyFloorDataToLevels(sourceFloor, targetLevels) {
  const sourceLevel = Number(sourceFloor.level);
  const sourceOverrides = overrides[sourceLevel]
    ? JSON.parse(JSON.stringify(overrides[sourceLevel]))
    : null;
  const sourceCamera = getFloorCameraState(sourceLevel);

  targetLevels.forEach(targetLevel => {
    floors.value.push({
      level: targetLevel,
      templateId: sourceFloor.templateId || defaultTemplateId(),
      name: sourceFloor.name || `F${targetLevel}`,
      thickness: normalizeFloorThickness(sourceFloor.thickness ?? floorThickness.value),
      opacity: normalizeOpacity(sourceFloor.opacity),
      showAllRoomNameLabels: Boolean(sourceFloor.showAllRoomNameLabels),
      viewLocked: Boolean(sourceFloor.viewLocked),
      editViewLocked: Boolean(sourceFloor.editViewLocked),
      customData: typeof sourceFloor.customData === 'string' ? sourceFloor.customData : '',
    });

    if (sourceOverrides) {
      overrides[targetLevel] = JSON.parse(JSON.stringify(sourceOverrides));
    } else {
      delete overrides[targetLevel];
    }

    delete tagsByFloor[targetLevel];

    if (sourceCamera) {
      const cloned = shiftCameraStateForFloor(sourceCamera, sourceLevel, targetLevel);
      setFloorCameraState(targetLevel, cloned);
    } else {
      ensureDefaultFloorCameraState(targetLevel, { overwrite: false });
    }
  });

  floors.value.sort((a, b) => Number(a.level) - Number(b.level));
  floorCount.value = floors.value.length;
}

function cloneTagForFloor(tag, sourceLevel, targetLevel) {
  return {
    ...JSON.parse(JSON.stringify(tag)),
    id: `tag-${uuidv4()}`,
    position: shiftTagPositionForLevel(tag.position, sourceLevel, targetLevel),
  };
}

// 【楼层间复制】把源楼层的自定义 JSON、空间覆盖与标注复制到目标楼层。
// 迁移说明：原实现会在复制时按设备编码把标签重新绑定到目标楼层的真实设备，
// 该逻辑依赖真实楼层/设备接口，已随业务解耦一并移除。
function copyTagsToLevels(sourceFloor, targetLevels) {
  const sourceLevel = Number(sourceFloor.level);
  const sourceOverrides = overrides[sourceLevel]
    ? JSON.parse(JSON.stringify(overrides[sourceLevel]))
    : null;
  const sourceTags = Array.isArray(tagsByFloor[sourceLevel]) ? tagsByFloor[sourceLevel] : [];
  const sourceCustomData = typeof sourceFloor.customData === 'string' ? sourceFloor.customData : '';

  targetLevels.forEach(targetLevel => {
    const targetFloor = floors.value.find(item => isSameFloorLevel(item.level, targetLevel));
    if (!targetFloor) return;

    targetFloor.customData = sourceCustomData;

    if (sourceOverrides) {
      overrides[targetLevel] = JSON.parse(JSON.stringify(sourceOverrides));
    } else {
      delete overrides[targetLevel];
    }

    if (sourceTags.length) {
      tagsByFloor[targetLevel] = sourceTags.map(tag => cloneTagForFloor(tag, sourceLevel, targetLevel));
    } else {
      delete tagsByFloor[targetLevel];
    }
  });

  if (selectedFloorLevel.value !== null) {
    const activeFloor = floors.value.find(item =>
      isSameFloorLevel(item.level, selectedFloorLevel.value)
    );
    if (activeFloor) {
      selectedFloorCustomData.value =
        typeof activeFloor.customData === 'string' ? activeFloor.customData : '';
      validateFloorCustomData(selectedFloorCustomData.value.trim());
    }
  }

  createBuilding();
  return true;
}

function confirmCopyFloor() {
  const sourceLevel = Number(copyFloorSourceLevel.value);
  const sourceFloor = floors.value.find(item => isSameFloorLevel(item.level, sourceLevel));
  if (!sourceFloor) {
    copyFloorError.value = `源楼层 F${sourceLevel} 不存在`;
    return;
  }

  const { levels, error } = parseCopyTargetLevels(copyFloorInput.value);
  if (error) {
    copyFloorError.value = error;
    return;
  }

  copyFloorError.value = '';
  copyFloorDataToLevels(sourceFloor, levels);
  copyFloorVisible.value = false;
  copyFloorInput.value = '';
  copyFloorSourceLevel.value = null;
}

function confirmCopyTags() {
  const sourceLevel = Number(copyTagsSourceLevel.value);
  const sourceFloor = floors.value.find(item => isSameFloorLevel(item.level, sourceLevel));
  if (!sourceFloor) {
    copyTagsError.value = `源楼层 F${sourceLevel} 不存在`;
    return;
  }

  const targetLevels = copyTagsTargetLevels.value
    .map(level => Number(level))
    .filter(level => Number.isFinite(level) && level > 0 && !isSameFloorLevel(level, sourceLevel));

  if (!targetLevels.length) {
    copyTagsError.value = '请至少选择一个目标楼层';
    return;
  }

  copyTagsError.value = '';
  copyTagsLoading.value = true;
  try {
    const uniqueTargetLevels = Array.from(new Set(targetLevels));
    copyTagsToLevels(sourceFloor, uniqueTargetLevels);
    copyTagsVisible.value = false;
    copyTagsSourceLevel.value = null;
    copyTagsTargetLevels.value = [];
    ElMessage.success('标注及空间覆盖数据已复制');
  } catch (error) {
    copyTagsError.value = '复制失败，请稍后重试';
  } finally {
    copyTagsLoading.value = false;
  }
}

watch(
  statusTypes,
  () => {
    ensureStatusKeys();
    normalizeStatusIds();
    refreshRoomColors();
  },
  { deep: true }
);

watch(copyFloorInput, () => {
  if (copyFloorError.value) copyFloorError.value = '';
});

watch(copyTagsTargetLevels, () => {
  if (copyTagsError.value) copyTagsError.value = '';
});

watch(
  groupTypes,
  () => {
    ensureGroupKeys();
    normalizeGroupIds();
  },
  { deep: true }
);

watch(
  roomOpacity,
  () => {
    updateVisuals();
  },
  { deep: false }
);

// 层间距变动时，实时调整楼层高度（无需重建几何）
watch(floorGap, val => {
  const gap = normalizeFloorGap(val);
  // clamp 回写，避免小于最小值
  if (gap !== floorGap.value) {
    floorGap.value = gap;
    return;
  }
  floorGroups.forEach(group => {
    const level = group.userData?.floorLevel || 1;
    group.position.y = (level - 1) * gap;
  });
  updateAllRoomLabelPositions();
});

// 楼层厚度变化需要重建挤出几何
watch(floorThickness, val => {
  const safe = normalizeFloorThickness(val);
  if (safe !== floorThickness.value) {
    floorThickness.value = safe;
    return;
  }
  syncAllFloorThickness(safe);
  createBuilding();
});

watch(viewScale, () => {
  applyViewScale();
});

watch(
  floors,
  () => {
    if (selectedFloorLevel.value) {
      const floor = floors.value.find(item => item.level === selectedFloorLevel.value);
      if (!floor) {
        selectedFloorLevel.value = null;
      } else {
        scheduleAutoSelectRoom();
      }
    }
  },
  { deep: true }
);

watch(selectedFloorLevel, () => {
  // forceHide 模式下名称显示范围依赖“当前选中楼层”，切楼层后立即刷新标签可见性。
  updateRoomNameVisibility();
  scheduleAutoSelectRoom();
});

watch(selectedMesh, () => {
  // 名称显示规则依赖 selectedMesh（整楼模式下仅选中空间显示名称），
  // 因此切换选中对象后需要重算标签创建/销毁。
  updateRoomNameVisibility();
});

watch(
  () => props.viewLocked,
  () => {
    applyViewLockState();
  },
  { immediate: true }
);

watch(selectedFloorInfo, () => {
  applyViewLockState();
});

watch(
  () => [props.useExternalRoomNameLabels, props.externalRoomNameLabelsVisible],
  () => {
    // 楼层详情页等外部开关变化时，立即同步标签可见性。
    updateRoomNameVisibility();
  }
);

watch(effectiveShowRoomNameLabels, () => {
  if (selectedMesh.value) {
    selectedShowLabelName.value = getRoomNameCheckboxValue(selectedMesh.value);
  }
});

watch(floorTemplateSignature, () => {
  createBuilding();
});

watch(
  () => props.initialFloorLevel,
  () => {
    initialFloorApplied.value = false;
    tryApplyInitialFloorSelection();
  }
);

function initFloors() {
  // 即使 startEmpty，也用全局默认层数初始化，便于新建大楼继承基础配置
  syncFloors(floorCount.value);
}

function buildRoomId(templateId, level, index) {
  if (!templateId) return '';
  const buildingPart = props.buildingId ? `_${props.buildingId}` : '';
  // 资源ID自动生成规则：模板ID + 大楼ID + 楼层 + 房间序号
  return `${templateId}${buildingPart}_F${level}_${index}`;
}

function syncAllFloorThickness(value = floorThickness.value) {
  const safe = normalizeFloorThickness(value);
  floors.value = floors.value.map(floor => ({
    ...floor,
    thickness: safe,
  }));
}

function serializeFloors() {
  return floors.value.map(floor => ({
    ...floor,
    thickness: normalizeFloorThickness(floorThickness.value),
    opacity: normalizeOpacity(floor.opacity),
    showAllRoomNameLabels: floor.showAllRoomNameLabels !== false,
    viewLocked: Boolean(floor.viewLocked),
    editViewLocked: Boolean(floor.editViewLocked),
    tags: tagsByFloor[floor.level] ? JSON.parse(JSON.stringify(tagsByFloor[floor.level])) : [],
  }));
}

function getStatusColor(statusId) {
  const status = statusTypes.value.find(item => item.key === statusId);
  return status ? status.color : statusTypes.value[0]?.color || '#94a3b8';
}

function applyViewScale() {
  if (!camera) return;
  const clamped = Math.max(0.2, Math.min(3, Number(viewScale.value) || 1));
  viewScale.value = clamped;
  if (camera.isPerspectiveCamera) {
    camera.zoom = clamped;
    camera.updateProjectionMatrix();
  }
}

function ensureOverride(level, templateRoomId) {
  if (!overrides[level]) {
    overrides[level] = {};
  }
  if (!overrides[level][templateRoomId]) {
    overrides[level][templateRoomId] = {};
  }
  return overrides[level][templateRoomId];
}

function updateSelectedRoomName() {
  if (!selectedMesh.value) return;
  const value = selectedRoomName.value.trim();
  selectedMesh.value.userData.name = value;
  const entry = ensureOverride(selectedFloorLevel.value, selectedTemplateRoomId.value);
  entry.name = value;
  updateRoomLabel(selectedMesh.value, value);
}

function updateSelectedStatus() {
  if (!selectedMesh.value) return;
  const sid = selectedStatusId.value;
  selectedMesh.value.userData.statusId = sid;
  const entry = ensureOverride(selectedFloorLevel.value, selectedTemplateRoomId.value);
  entry.statusId = sid;
  selectedMesh.value.material.color.set(getStatusColor(sid));
  updateVisuals();
}

function updateSelectedGroup() {
  if (!selectedMesh.value) return;
  const gid = selectedGroupId.value;
  selectedMesh.value.userData.groupId = gid;
  const entry = ensureOverride(selectedFloorLevel.value, selectedTemplateRoomId.value);
  entry.groupId = gid;
}

function updateSelectedThickness() {
  if (!selectedMesh.value) return;
  const t = normalizeFloorThickness(selectedThickness.value);
  selectedThickness.value = t;
  const entry = ensureOverride(selectedFloorLevel.value, selectedTemplateRoomId.value);
  entry.thickness = t;
  const sel = {
    floorLevel: selectedFloorLevel.value,
    roomId: selectedMesh.value.userData.id,
    templateRoomId: selectedTemplateRoomId.value,
  };
  createBuilding();
  const found = rooms.find(
    m => m.userData.floorLevel === sel.floorLevel && m.userData.id === sel.roomId
  );
  if (found) {
    showPropertyPanel(found);
  } else {
    hidePropertyPanel();
  }
}

function updateSelectedRoomData() {
  if (!selectedMesh.value) return;
  const value = selectedRoomData.value.trim();
  if (!validateCustomData(value)) return;
  selectedMesh.value.userData.customData = value;
  const entry = ensureOverride(selectedFloorLevel.value, selectedTemplateRoomId.value);
  entry.customData = value;
}

function updateSelectedShowLabelName() {
  if (!selectedMesh.value) return;
  const value = Boolean(selectedShowLabelName.value);
  selectedMesh.value.userData.showLabelName = value;
  // 标记为“手动配置过该空间名称显示策略”，用于在全局开关关闭时仍支持“只显示部分空间名”。
  selectedMesh.value.userData.showLabelNamePinned = true;
  const entry = ensureOverride(selectedFloorLevel.value, selectedTemplateRoomId.value);
  entry.showLabelName = value;
  entry.showLabelNamePinned = true;
  refreshRoomLabel(selectedMesh.value, selectedRoomName.value);
}

function getRoomNameCheckboxValue(mesh) {
  if (!mesh) return true;
  const enabled = mesh.userData.showLabelName !== false;
  const pinned = mesh.userData.showLabelNamePinned === true;
  // 楼层“全部显示”关闭时，复选框语义切为“该空间是否被点名显示”，与 shouldShowRoomName 保持一致。
  const floorAllEnabled = getFloorShowAllRoomNameLabels(mesh.userData?.floorLevel);
  if (!floorAllEnabled) {
    return enabled && pinned;
  }
  return enabled;
}

function updateSelectedRoomNameMovable() {
  if (!selectedMesh.value) return;
  const value = Boolean(selectedRoomNameMovable.value);
  selectedMesh.value.userData.roomNameMovable = value;
  const entry = ensureOverride(selectedFloorLevel.value, selectedTemplateRoomId.value);
  entry.roomNameMovable = value;
  if (!value && draggingRoomName.roomUuid === selectedMesh.value.uuid) {
    stopDraggingRoomName();
  }
}

function toggleSelectedRoomHighlight() {
  if (!selectedMesh.value) {
    selectedRoomHighlightPinned.value = false;
    return;
  }
  selectedRoomHighlightPinned.value = !selectedRoomHighlightPinned.value;
  updateVisuals();
  updateRoomNameScreens();
}

function startDragSelectedRoomName() {
  if (!selectedMesh.value || !selectedFloorLevel.value) return;
  if (!selectedRoomNameMovable.value) {
    showDialog('请先开启“允许拖动名称位置”');
    return;
  }
  if (addingTagMode.value || draggingTag.id) {
    showDialog('请先完成标注放置/拖动，再调整空间名称位置');
    return;
  }
  draggingRoomName.roomUuid = selectedMesh.value.uuid;
  draggingRoomName.floor = selectedFloorLevel.value;
  setControlsDragGuard(true);
}

function updateRoomNameVisibility() {
  rooms.forEach(mesh => {
    refreshRoomLabel(mesh, mesh.userData?.name || '');
  });
  updateRoomNameScreens();
}

function normalizeStatusIds() {
  const ids = new Set(statusTypes.value.map(item => item.key));
  const fallback = statusTypes.value[0]?.key || 'normal';
  if (!ids.has(selectedStatusId.value)) {
    selectedStatusId.value = fallback;
  }
  if (selectedMesh.value) {
    selectedMesh.value.userData.statusId = selectedStatusId.value;
  }
  Object.values(overrides).forEach(floorOverrides => {
    Object.values(floorOverrides).forEach(entry => {
      if (entry.statusId && !ids.has(entry.statusId)) {
        entry.statusId = fallback;
      }
    });
  });
  rooms.forEach(mesh => {
    if (!ids.has(mesh.userData.statusId)) {
      mesh.userData.statusId = fallback;
    }
  });
  Object.values(tagsByFloor).forEach(tags => {
    (Array.isArray(tags) ? tags : []).forEach(tag => {
      if (tag.statusId && !ids.has(tag.statusId)) {
        tag.statusId = fallback;
      }
    });
  });
}

function normalizeGroupIds() {
  const ids = new Set(groupTypes.value.map(item => item.key));
  const fallback = groupTypes.value[0]?.key || 'group-a';
  if (!ids.has(selectedGroupId.value)) {
    selectedGroupId.value = fallback;
  }
  if (selectedMesh.value) {
    selectedMesh.value.userData.groupId = selectedGroupId.value;
  }
  Object.values(overrides).forEach(floorOverrides => {
    Object.values(floorOverrides).forEach(entry => {
      if (entry.groupId && !ids.has(entry.groupId)) {
        entry.groupId = fallback;
      }
    });
  });
  rooms.forEach(mesh => {
    if (!ids.has(mesh.userData.groupId)) {
      mesh.userData.groupId = fallback;
    }
  });
}

function refreshRoomColors() {
  rooms.forEach(mesh => {
    const color = getStatusColor(mesh.userData.statusId);
    mesh.material.color.set(color);
  });
}

function generateStatusKey(prefix) {
  return `${prefix}-${uuidv4()}`;
}

function ensureStatusKeys() {
  const used = new Set();
  statusTypes.value.forEach((status, index) => {
    if (!status.key || typeof status.key !== 'string' || !status.key.trim()) {
      status.key = status.name === '正常' ? 'normal' : generateStatusKey(`status-${index + 1}`);
    }
    let key = status.key.trim();
    if (used.has(key)) {
      key = generateStatusKey(key);
      status.key = key;
    }
    used.add(key);
  });
}

function generateGroupKey(prefix) {
  return `${prefix}-${uuidv4()}`;
}

function ensureGroupKeys() {
  const used = new Set();
  groupTypes.value.forEach((group, index) => {
    if (!group.key || typeof group.key !== 'string' || !group.key.trim()) {
      group.key = generateGroupKey(`group-${index + 1}`);
    }
    let key = group.key.trim();
    if (used.has(key)) {
      key = generateGroupKey(key);
      group.key = key;
    }
    used.add(key);
  });
}

// 【标注 / 数据入口】获取某层标注数组；如不存在则自动初始化。
function ensureTagList(level) {
  if (!tagsByFloor[level]) {
    tagsByFloor[level] = [];
  }
  return tagsByFloor[level];
}

function setTagPanelRef(tagId, el) {
  if (!tagId) return;
  if (el) {
    tagPanelRefs[tagId] = el;
    return;
  }
  delete tagPanelRefs[tagId];
}

function scrollToTagPanel(tagId) {
  if (!tagId) return;
  nextTick(() => {
    const el = tagPanelRefs[tagId];
    if (el?.scrollIntoView) {
      el.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    }
  });
}

function startAddTag() {
  if (!canEditTags.value) return;
  if (draggingRoomName.roomUuid) {
    showDialog('请先完成当前空间名称拖拽');
    return;
  }
  if (draggingTag.id) {
    showDialog('请先完成当前标注拖拽或锁定后再添加新标注');
    return;
  }
  if (!selectedFloorLevel.value) {
    showDialog('请先选择楼层');
    return;
  }
  addingTagMode.value = true;
  draggingTag.id = '';
  draggingTag.floor = null;
}

function placeTagAt(point) {
  if (!canEditTags.value || !selectedFloorLevel.value) return;
  if (!point) {
    showDialog('请在楼层区域点击放置标注');
    return;
  }
  const list = ensureTagList(selectedFloorLevel.value);
  const tag = {
    id: `tag-${uuidv4()}`,
    label: '新标注',
    statusId: statusTypes.value[0]?.key || 'normal',
    groupId: '',
    customData: '',
    showLabelName: false,
    locked: false,
    position: { x: point.x, y: point.y, z: point.z },
  };
  list.push(tag);
  addingTagMode.value = false;
  updateTagScreens();
}

function copyActiveTagAt(point) {
  if (!canEditTags.value || !selectedFloorLevel.value || !activeTagId.value || !point) return false;
  const list = ensureTagList(selectedFloorLevel.value);
  const source = list.find(tag => tag.id === activeTagId.value);
  if (!source) return false;
  const id = `tag-${uuidv4()}`;
  const copied = {
    ...JSON.parse(JSON.stringify(source)),
    id,
    position: { x: point.x, y: point.y, z: point.z },
  };
  list.push(copied);
  activeTagId.value = id;
  updateTagScreens();
  scrollToTagPanel(id);
  return true;
}

function beginDragTag(tag, event = null, options = {}) {
  if (!canEditTags.value) return;
  if (tag.locked) return;
  if (draggingRoomName.roomUuid) {
    showDialog('请先完成当前空间名称拖拽');
    return;
  }
  setActiveTag(tag);
  draggingTag.id = tag.id;
  draggingTag.floor = selectedFloorLevel.value;
  draggingTag.pointerId = event?.pointerId ?? null;
  draggingTag.startX = Number(event?.clientX) || 0;
  draggingTag.startY = Number(event?.clientY) || 0;
  draggingTag.moved = Boolean(options.force);
  draggingTag.force = Boolean(options.force);
  addingTagMode.value = false;
}

function moveDraggingTag(point) {
  if (!draggingTag.id || !draggingTag.floor) return;
  const list = ensureTagList(draggingTag.floor);
  const target = list.find(t => t.id === draggingTag.id);
  if (!target) return;
  target.position = { x: point.x, y: point.y, z: point.z };
  updateTagScreens();
}

function removeTag(tag) {
  if (!selectedFloorLevel.value) return;
  const list = ensureTagList(selectedFloorLevel.value);
  const idx = list.findIndex(t => t.id === tag.id);
  if (idx >= 0) list.splice(idx, 1);
  delete tagScreens[tag.id];
  delete tagPanelRefs[tag.id];
  if (activeTagId.value === tag.id) {
    activeTagId.value = '';
  }
}

async function clearSelectedFloorTags() {
  const level = Number(selectedFloorLevel.value);
  if (!Number.isFinite(level) || !canEditTags.value) return;
  const list = tagsByFloor[level] || [];
  if (!list.length) return;
  try {
    await ElMessageBox.confirm(
      `确认删除 F${level} 的全部 ${list.length} 个标注吗？删除后无法恢复。`,
      '删除楼层标注确认',
      {
        type: 'warning',
        confirmButtonText: '确认删除',
        cancelButtonText: '取消',
      }
    );
  } catch {
    return;
  }
  list.forEach(tag => {
    if (tag?.id) {
      delete tagScreens[tag.id];
      delete tagPanelRefs[tag.id];
    }
  });
  tagsByFloor[level] = [];
  activeTagId.value = '';
  addingTagMode.value = false;
  draggingTag.id = '';
  updateTagScreens();
  ElMessage.success(`F${level} 的全部标注已删除`);
}

function setAllSelectedFloorTagNamesVisible(visible) {
  const level = Number(selectedFloorLevel.value);
  if (!Number.isFinite(level) || !canEditTags.value) return;
  const tags = tagsByFloor[level] || [];
  if (!tags.length) return;
  tags.forEach(tag => {
    tag.showLabelName = visible;
  });
  updateTagScreens();
}

function canUseTagHighlight() {
  return props.enableTagHighlight && !props.viewerOnly;
}

function setActiveTag(tag) {
  if (!canUseTagHighlight()) return;
  const nextId = tag?.id || '';
  activeTagId.value = nextId;
  scrollToTagPanel(nextId);
}

function handleTagPanelClick(tag) {
  if (!canUseTagHighlight()) return;
  setActiveTag(tag);
}

function clearActiveTag(tag) {
  if (!canUseTagHighlight()) return;
  if (!tag?.id) return;
  if (activeTagId.value === tag.id) {
    activeTagId.value = '';
  }
}

function tagDisplayText(tag) {
  return tag?.label || '标注';
}

function tagTooltipText(tag) {
  return tagDisplayText(tag);
}

function getTagColor(tag) {
  return getStatusColor(tag?.statusId);
}

function tagStyle(tag) {
  const screen = tagScreens[tag.id];
  if (!screen || !screen.visible) return { display: 'none' };
  return {
    position: 'absolute',
    left: `${screen.x}px`,
    top: `${screen.y}px`,
    transform: 'translate(-50%, -50%)',
    cursor: tag.locked ? 'pointer' : 'grab',
    zIndex: activeTagId.value === tag.id ? 8 : 5,
    borderColor: getTagColor(tag),
  };
}

function roomNameOverlayStyle(item) {
  return {
    left: `${item.x}px`,
    top: `${item.y}px`,
    transform: 'translate(-50%, -50%)',
    zIndex: item.active ? 7 : 6,
    textShadow: '-0.8px 0 #ffffff, 0 0.8px #ffffff, 0.8px 0 #ffffff, 0 -0.8px #ffffff',
  };
}

function updateTagScreens() {
  // 标注为屏幕空间 2D 覆盖层：用 3D 坐标投影到屏幕，只随相机平移/缩放；
  // 不随楼层模型旋转，始终面向屏幕。如需随楼层转动，可改用 3D billboard/Sprite。
  Object.keys(tagScreens).forEach(key => delete tagScreens[key]);
  if (!renderer || !camera || !selectedFloorLevel.value) return;
  const tags = tagsByFloor[selectedFloorLevel.value] || [];
  const projection = getOverlayProjectionRect();
  tags.forEach(tag => {
    if (!tag.position) return;
    const v = new THREE.Vector3(tag.position.x, tag.position.y, tag.position.z);
    v.project(camera);
    const visible = v.z >= -1 && v.z <= 1;
    tagScreens[tag.id] = {
      x: ((v.x + 1) / 2) * projection.width + projection.offsetX,
      y: ((-v.y + 1) / 2) * projection.height + projection.offsetY,
      visible,
    };
  });
}

function getRoomLabelAnchorWorld(mesh, target = new THREE.Vector3()) {
  mesh.updateWorldMatrix(true, false);
  const worldBox = new THREE.Box3().setFromObject(mesh);
  if (worldBox.isEmpty()) return null;
  worldBox.getCenter(tempRoomNameCenter);
  target.set(tempRoomNameCenter.x, worldBox.max.y + 0.02, tempRoomNameCenter.z);
  return target;
}

function updateRoomNameScreens() {
  if (!renderer || !camera || !canRenderRoomNameOverlay.value) {
    roomNameScreens.value = [];
    return;
  }

  const projection = getOverlayProjectionRect();
  const next = [];

  rooms.forEach(mesh => {
    if (!isSameFloorLevel(mesh.userData?.floorLevel, selectedFloorLevel.value)) return;

    const text = mesh.userData?.name || mesh.userData?.templateRoomId || '空间';
    const subText = mesh.userData?.showLabelExtra === false ? '' : mesh.userData?.labelExtra || '';
    const showName = shouldShowRoomName(mesh, text);
    const showExtra = Boolean(subText);
    if (!showName && !showExtra) return;

    const anchor = getRoomLabelAnchorWorld(mesh, tempRoomNameTop);
    if (!anchor) return;
    const offset = normalizeRoomNameOffset(mesh.userData?.roomNameOffset);
    tempRoomNameTop.set(anchor.x + offset.x, anchor.y + offset.y, anchor.z + offset.z);
    tempRoomNameTop.project(camera);

    if (tempRoomNameTop.z < -1 || tempRoomNameTop.z > 1) return;

    next.push({
      id: mesh.uuid,
      text: showName ? text : subText,
      subText: showName && showExtra ? subText : '',
      x: ((tempRoomNameTop.x + 1) / 2) * projection.width + projection.offsetX,
      y: ((-tempRoomNameTop.y + 1) / 2) * projection.height + projection.offsetY,
      active: mesh === selectedMesh.value,
      highlighted: selectedRoomHighlightPinned.value && mesh === selectedMesh.value,
    });
  });

  roomNameScreens.value = next;
}

function getFloorHeight(level) {
  const group = floorGroups.find(g => g.userData?.floorLevel === level);
  if (group) return group.position.y;
  const gap = normalizeFloorGap(floorGap.value);
  return (Number(level) - 1) * gap;
}

function isSameFloorLevel(a, b) {
  // 历史问题：floor level 可能来自路由字符串（"2"）或数值（2），
  // 之前用 === 会匹配失败，导致“自动补选房间”不生效。
  return Number(a) === Number(b);
}

function normalizeVector3Like(input, fallback) {
  const x = Number(input?.x);
  const y = Number(input?.y);
  const z = Number(input?.z);
  return {
    x: Number.isFinite(x) ? x : fallback.x,
    y: Number.isFinite(y) ? y : fallback.y,
    z: Number.isFinite(z) ? z : fallback.z,
  };
}

function normalizeRoomNameOffset(input) {
  return normalizeVector3Like(input, { x: 0, y: 0, z: 0 });
}

function normalizeCameraState(state) {
  if (!state || typeof state !== 'object') return null;
  const fallbackPosition = camera
    ? { x: camera.position.x, y: camera.position.y, z: camera.position.z }
    : { x: 180, y: 180, z: 250 };
  const fallbackTarget = controls?.target
    ? { x: controls.target.x, y: controls.target.y, z: controls.target.z }
    : { x: 0, y: 0, z: 0 };
  const fallbackUp = { x: 0, y: 1, z: 0 };
  const position = normalizeVector3Like(state.position, fallbackPosition);
  const target = normalizeVector3Like(state.target, fallbackTarget);
  const up = normalizeVector3Like(state.up, fallbackUp);
  const zoomRaw = Number(state.zoom);
  const zoom = Number.isFinite(zoomRaw) ? zoomRaw : camera?.zoom || 1;
  return { position, target, up, zoom };
}

function cloneCameraState(state) {
  const normalized = normalizeCameraState(state);
  if (!normalized) return null;
  return {
    position: { ...normalized.position },
    target: { ...normalized.target },
    up: { ...normalized.up },
    zoom: normalized.zoom,
  };
}

// 【视角 / 采集】读取当前相机位置、缩放和 target，用于保存视角。
function captureCurrentCameraState() {
  if (!camera) return null;
  return {
    position: { x: camera.position.x, y: camera.position.y, z: camera.position.z },
    up: { x: camera.up.x, y: camera.up.y, z: camera.up.z },
    zoom: camera.zoom,
    target: controls?.target
      ? { x: controls.target.x, y: controls.target.y, z: controls.target.z }
      : { x: 0, y: 0, z: 0 },
  };
}

// 【视角 / 恢复】把保存过的相机状态重新应用到当前场景。
function applyCameraState(state) {
  if (!camera || !controls) return false;
  const normalized = normalizeCameraState(state);
  if (!normalized) return false;
  isProgrammaticCameraUpdate = true;
  suppressCameraStateWriteUntil = Date.now() + 300;
  const target = new THREE.Vector3(
    normalized.target.x,
    normalized.target.y,
    normalized.target.z
  );
  camera.position.set(normalized.position.x, normalized.position.y, normalized.position.z);
  camera.up.set(normalized.up.x, normalized.up.y, normalized.up.z);
  camera.zoom = normalized.zoom;
  camera.lookAt(target);
  camera.updateMatrixWorld(true);
  camera.updateProjectionMatrix();
  controls.target.copy(target);
  controls.update();
  isProgrammaticCameraUpdate = false;
  updateTagScreens();
  refreshSelectedFloorCameraJson();
  return true;
}

function getFloorCameraState(level) {
  const key = String(Number(level));
  if (!key || key === 'NaN') return null;
  return cloneCameraState(floorCameraStates[key]);
}

function formatCameraStateJson(state) {
  const cloned = cloneCameraState(state);
  return cloned ? JSON.stringify(cloned, null, 2) : '';
}

function refreshSelectedFloorCameraJson() {
  if (selectedFloorLevel.value === null) {
    selectedFloorCameraJson.value = '';
    return;
  }
  selectedFloorCameraJson.value = formatCameraStateJson(getFloorCameraState(selectedFloorLevel.value));
}

function setFloorCameraState(level, state) {
  const key = String(Number(level));
  if (!key || key === 'NaN') return;
  const cloned = cloneCameraState(state);
  if (!cloned) return;
  floorCameraStates[key] = cloned;
  if (isSameFloorLevel(level, selectedFloorLevel.value)) {
    selectedFloorCameraJson.value = formatCameraStateJson(cloned);
  }
}

function buildDefaultFloorCameraState(level) {
  const numericLevel = Number(level);
  if (!Number.isFinite(numericLevel)) return cloneCameraState(DEFAULT_FLOOR_CAMERA_STATE);

  // 关键：默认视角不使用“固定绝对 Y”，而是基于楼层高度做平移。
  // 这样低楼层不会被高楼层视角“挤到画面底部”。
  const gap = normalizeFloorGap(floorGap.value);
  const sourceFloorY = (DEFAULT_FLOOR_CAMERA_SOURCE_LEVEL - 1) * gap;
  const targetFloorY = (numericLevel - 1) * gap;
  const positionYOffset = DEFAULT_FLOOR_CAMERA_STATE.position.y - sourceFloorY;
  const targetYOffset = DEFAULT_FLOOR_CAMERA_STATE.target.y - sourceFloorY;

  return cloneCameraState({
    position: {
      x: DEFAULT_FLOOR_CAMERA_STATE.position.x,
      y: targetFloorY + positionYOffset,
      z: DEFAULT_FLOOR_CAMERA_STATE.position.z,
    },
    target: {
      x: DEFAULT_FLOOR_CAMERA_STATE.target.x,
      y: targetFloorY + targetYOffset,
      z: DEFAULT_FLOOR_CAMERA_STATE.target.z,
    },
    up: { x: 0, y: 0, z: -1 },
    zoom: DEFAULT_FLOOR_CAMERA_STATE.zoom,
  });
}

function ensureDefaultFloorCameraState(level, options = {}) {
  const { overwrite = false } = options;
  const key = String(Number(level));
  if (!key || key === 'NaN') return;
  if (!overwrite && floorCameraStates[key]) return;
  setFloorCameraState(Number(level), buildDefaultFloorCameraState(level));
}

function ensureAllFloorsHaveCameraStates() {
  floors.value.forEach(floor => {
    ensureDefaultFloorCameraState(floor.level, { overwrite: false });
  });
}

function shiftCameraStateForFloor(sourceState, sourceLevel, targetLevel) {
  const cloned = cloneCameraState(sourceState);
  if (!cloned) return null;
  const sourceY = getFloorHeight(sourceLevel);
  const targetY = getFloorHeight(targetLevel);
  const deltaY = targetY - sourceY;
  cloned.position.y = (Number(cloned.position.y) || 0) + deltaY;
  cloned.target.y = (Number(cloned.target.y) || 0) + deltaY;
  return cloned;
}

function applyDefaultViewToSelectedFloor() {
  const level = Number(selectedFloorInfo.value?.level);
  if (!Number.isFinite(level) || level <= 0) {
    showDialog('请先选择楼层');
    return;
  }
  const nextState = buildDefaultFloorCameraState(level);
  setFloorCameraState(level, nextState);
  applyCameraState(nextState);
}

function applySelectedFloorCameraToAllFloors() {
  const sourceLevel = Number(selectedFloorInfo.value?.level);
  if (!Number.isFinite(sourceLevel) || sourceLevel <= 0) {
    showDialog('请先选择楼层');
    return;
  }
  // 用户通常是调整完当前画面后立即点击“视角应用到所有楼层”。
  // 这里必须优先读取实时相机，避免使用 floorCameraStates 中尚未同步的旧视角。
  const sourceState = captureCurrentCameraState() || getFloorCameraState(sourceLevel);
  if (!sourceState) {
    showDialog('当前楼层暂无可用视角配置');
    return;
  }
  setFloorCameraState(sourceLevel, sourceState);
  floors.value.forEach(floor => {
    const targetLevel = Number(floor.level);
    if (!Number.isFinite(targetLevel) || targetLevel <= 0) return;
    const nextState = shiftCameraStateForFloor(sourceState, sourceLevel, targetLevel);
    if (nextState) setFloorCameraState(targetLevel, nextState);
  });
  refreshSelectedFloorCameraJson();
}

function getTopViewUpVector(angle = 0) {
  const normalizedAngle = ((Number(angle) % 360) + 360) % 360;
  const rad = THREE.MathUtils.degToRad(normalizedAngle);
  return {
    x: -Math.sin(rad),
    y: 0,
    z: -Math.cos(rad),
  };
}

function buildTopOrthographicFloorCameraState(level, directionAngle = 0) {
  if (!camera) return null;
  const group = floorGroups.find(item => isSameFloorLevel(item.userData?.floorLevel, level));
  if (!group) return null;
  const box = getFocusBox(group);
  if (!box || box.isEmpty?.()) return null;

  const center = new THREE.Vector3();
  const size = new THREE.Vector3();
  box.getCenter(center);
  box.getSize(size);

  const width = Math.max(size.x, 1);
  const depth = Math.max(size.z, 1);
  const height = Math.max(size.y, 1);
  const viewportAspect = Math.max(camera.aspect || 1, 1e-3);
  const verticalFov = THREE.MathUtils.degToRad(camera.fov || 45);
  const visibleSize = Math.max(depth, width / viewportAspect) * 1.25;
  const distance = Math.max(
    visibleSize / (2 * Math.tan(verticalFov / 2)),
    height + 80,
    120
  );
  const topOffset = new THREE.Vector3(distance * 0.001, distance, distance * 0.001);

  return cloneCameraState({
    position: {
      x: center.x + topOffset.x,
      y: center.y + topOffset.y,
      z: center.z + topOffset.z,
    },
    target: {
      x: center.x,
      y: center.y,
      z: center.z,
    },
    up: getTopViewUpVector(directionAngle),
    zoom: 1,
  });
}

function applyTopOrthographicViewToSelectedFloor(directionAngle = 0) {
  const level = Number(selectedFloorInfo.value?.level);
  if (!Number.isFinite(level) || level <= 0) {
    showDialog('请先选择楼层');
    return;
  }
  const nextState = buildTopOrthographicFloorCameraState(level, directionAngle);
  if (!nextState) {
    showDialog('当前楼层暂无可用模型');
    return;
  }
  setFloorCameraState(level, nextState);
  applyTopCameraState(nextState);
}

function applyTopCameraState(state) {
  if (!camera || !controls) return false;
  const normalized = normalizeCameraState(state);
  if (!normalized) return false;
  isProgrammaticCameraUpdate = true;
  suppressCameraStateWriteUntil = Date.now() + 500;
  const target = new THREE.Vector3(
    normalized.target.x,
    normalized.target.y,
    normalized.target.z
  );
  camera.up.set(0, 1, 0);
  camera.quaternion.identity();
  camera.position.set(normalized.position.x, normalized.position.y, normalized.position.z);
  camera.up.set(normalized.up.x, normalized.up.y, normalized.up.z).normalize();
  camera.zoom = normalized.zoom;
  camera.lookAt(target);
  camera.updateMatrixWorld(true);
  camera.updateProjectionMatrix();
  resetOrbitControlsForCameraState(target);
  controls.target.copy(target);
  controls.update();
  isProgrammaticCameraUpdate = false;
  updateAllRoomLabelOrientations();
  updateTagScreens();
  updateRoomNameScreens();
  refreshSelectedFloorCameraJson();
  requestAnimationFrame(() => {
    updateTagScreens();
    updateRoomNameScreens();
  });
  return true;
}

function resetOrbitControlsForCameraState(target) {
  if (!camera || !renderer) return;
  if (controls) {
    controls.removeEventListener?.('change', onControlsChange);
    controls.dispose?.();
  }
  controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.target.copy(target);
  controls.addEventListener('change', onControlsChange);
  applyViewLockState();
}

function getFocusBox(group) {
  const box = new THREE.Box3();
  group?.traverse?.(obj => {
    if (obj.isMesh && obj.userData?.isRoom) {
      box.expandByObject(obj);
    }
  });
  if (!box.isEmpty()) return box;
  return new THREE.Box3().setFromObject(group);
}

function focusCameraToBox(box, options = {}) {
  if (!box || box.isEmpty?.() || !controls || !camera) return;
  const {
    fitView = false,
    targetYOffsetRatio = 0.2,
    targetYOffsetMinRatio = 0.12,
    padding = 1.18,
  } = options;
  const center = new THREE.Vector3();
  box.getCenter(center);

  if (!fitView) {
    // 保持相机与目标的相对向量，避免普通切层时画面抖动
    const offset = new THREE.Vector3().copy(camera.position).sub(controls.target);
    isProgrammaticCameraUpdate = true;
    controls.target.copy(center);
    camera.position.copy(center.clone().add(offset));
    camera.updateProjectionMatrix();
    controls.update();
    isProgrammaticCameraUpdate = false;
    updateTagScreens();
    return;
  }

  const size = new THREE.Vector3();
  box.getSize(size);
  const safeHeight = Math.max(size.y, 1);
  const verticalFov = THREE.MathUtils.degToRad(camera.fov || 45);
  const horizontalFov =
    2 * Math.atan(Math.tan(verticalFov / 2) * Math.max(camera.aspect || 1, 1e-3));
  const sphere = box.getBoundingSphere(new THREE.Sphere());
  const radius = Math.max(sphere.radius, 1);
  const fitHeightDistance = radius / Math.sin(verticalFov / 2);
  const fitWidthDistance = radius / Math.sin(horizontalFov / 2);
  const distance = Math.max(fitHeightDistance, fitWidthDistance) * padding;

  const direction = new THREE.Vector3().copy(camera.position).sub(controls.target);
  if (direction.lengthSq() < 1e-6) {
    direction.set(1, 0.9, 1);
  }
  // 详情页聚焦时避免角度过陡，否则高楼层容易贴近页面顶部。
  direction.y = Math.min(Math.max(direction.y, 0.45), 0.85);
  direction.normalize();

  const target = center.clone();
  target.y -= Math.max(safeHeight * targetYOffsetRatio, radius * targetYOffsetMinRatio);
  isProgrammaticCameraUpdate = true;
  controls.target.copy(target);
  camera.position.copy(center.clone().add(direction.multiplyScalar(distance)));
  camera.updateProjectionMatrix();
  controls.update();
  isProgrammaticCameraUpdate = false;
  updateTagScreens();
}

function focusOnGroup(group, options = {}) {
  if (!group || !controls || !camera) return;
  const box = getFocusBox(group);
  focusCameraToBox(box, options);
}

function getFloorFocusCenter(level) {
  const group = floorGroups.find(item => isSameFloorLevel(item.userData?.floorLevel, level));
  if (!group) return null;
  const box = getFocusBox(group);
  if (!box || box.isEmpty?.()) return null;
  return box.getCenter(new THREE.Vector3());
}

function normalizeSelectedFloorOrbitTarget(level) {
  if (!props.viewerOnly || !controls || !camera) return;
  const center = getFloorFocusCenter(level);
  if (!center) return;
  const delta = center.clone().sub(controls.target);
  if (delta.lengthSq() < 1e-6) return;
  isProgrammaticCameraUpdate = true;
  controls.target.copy(center);
  camera.position.add(delta);
  camera.updateProjectionMatrix();
  controls.update();
  isProgrammaticCameraUpdate = false;
  updateTagScreens();
  updateRoomNameScreens();
}

function alignCameraToCenterY(centerY) {
  if (!controls || !camera || !Number.isFinite(centerY)) return;
  const deltaY = centerY - controls.target.y;
  if (Math.abs(deltaY) < 1e-3) return;
  isProgrammaticCameraUpdate = true;
  controls.target.y += deltaY;
  camera.position.y += deltaY;
  camera.updateProjectionMatrix();
  controls.update();
  isProgrammaticCameraUpdate = false;
}

// 【视角 / 聚焦】聚焦到指定楼层；可选择自动居中或恢复已保存视角。
function focusOnFloorLevel(level, options = {}) {
  if (!controls || !camera) return;
  const { preferFit = false } = options;
  const saved = getFloorCameraState(level);
  if (saved && !preferFit) {
    // 只要该楼层有已保存视角，优先恢复已保存视角。
    // 这能确保楼层详情页/外部楼层切换时视角一致，不会回退到默认聚焦导致“偏上/不一致”。
    applyCameraState(saved);
    normalizeSelectedFloorOrbitTarget(level);
    return;
  }
  const targetGroup = floorGroups.find(group =>
    isSameFloorLevel(group.userData?.floorLevel, level)
  );
  focusOnGroup(targetGroup, { fitView: true });
  normalizeSelectedFloorOrbitTarget(level);
}

function restoreGlobalCameraState() {
  if (!globalCameraState.value) return false;
  return applyCameraState(globalCameraState.value);
}

function onControlsChange() {
  updateTagScreens();
  updateRoomNameScreens();
  if (isProgrammaticCameraUpdate) return;
  if (Date.now() < suppressCameraStateWriteUntil) return;
  // 拖拽/缩放视角时按上下文写入对应存储：
  // - 选中楼层：写入该楼层独立视角
  // - 未选中楼层：写入整楼视角
  const state = captureCurrentCameraState();
  if (!state) return;
  if (selectedFloorLevel.value !== null) {
    setFloorCameraState(selectedFloorLevel.value, state);
    refreshSelectedFloorCameraJson();
  } else {
    globalCameraState.value = cloneCameraState(state);
  }
}

function handleFloorClick(level, event) {
  if (!event) return;
  const target = event.target;
  if (
    target?.closest?.('.el-select') ||
    target?.closest?.('.el-input') ||
    target?.closest?.('.el-input-number')
  ) {
    return;
  }
  selectFloorByLevel(level, { preferFit: !getFloorCameraState(level) });
}

function goToFloorDetail() {
  if (!props.buildingId || !selectedFloorInfo.value) return;
  router.push({
    path: '/floor-detail',
    query: {
      id: props.buildingId,
      level: String(selectedFloorInfo.value.level),
      panel: showFloorDetailPanel.value ? '1' : '0',
    },
  });
}

// 【交互 / 楼层入口】点击楼层后的统一入口：切换楼层、聚焦视角、刷新右侧信息。
function selectFloorByLevel(level, options = {}) {
  if (isSameFloorLevel(selectedFloorLevel.value, level) && !selectedMesh.value) {
    selectedFloorLevel.value = null;
    selectedFloorCustomData.value = '';
    selectedFloorCameraJson.value = '';
    selectedFloorOpacity.value = normalizeOpacity(roomOpacity.value);
    selectedFloorViewLocked.value = false;
    selectedFloorEditViewLocked.value = false;
    spaceEditEnabled.value = false;
    selectedRoomHighlightPinned.value = false;
    activeTagId.value = '';
    floorCustomDataError.value = '';
    hidePropertyPanel();
    stopDraggingRoomName();
    // 取消楼层聚焦时优先恢复“整楼视角”，保持楼层视角与整楼视角互不干扰。
    restoreGlobalCameraState();
  } else {
    const { preferFit = false } = options;
    selectedFloorLevel.value = level;
    selectedMesh.value = null;
    selectedTemplateRoomId.value = null;
    selectedRoomName.value = '';
    selectedRoomData.value = '';
    const floor = floors.value.find(item => item.level === level);
    selectedFloorCustomData.value = floor?.customData || '';
    selectedFloorOpacity.value = normalizeOpacity(floor?.opacity);
    selectedFloorViewLocked.value = resolveFloorViewLocked(level);
    selectedFloorEditViewLocked.value = resolveFloorEditViewLocked(level);
    spaceEditEnabled.value = false;
    selectedRoomHighlightPinned.value = false;
    selectedRoomNameMovable.value = false;
    activeTagId.value = '';
    validateFloorCustomData(selectedFloorCustomData.value.trim());
    hidePropertyPanel();
    stopDraggingRoomName();

    // 先尝试使用该楼层已保存视角；无保存记录时退回默认聚焦逻辑。
    focusOnFloorLevel(level, { preferFit: preferFit || !getFloorCameraState(level) });
    refreshSelectedFloorCameraJson();
    logFloorClick(level);

    if (spaceEditEnabled.value && (!props.viewerOnly || props.enableTagEdit)) {
      // 编辑态选中楼层时自动挑选该楼层第一个房间，以呈现与“点击空间”一致的透明/高亮效果。
      autoSelectFirstRoomIfNeeded();
    }
  }
  updateVisuals();
  updateTagScreens();
}

function updateVisuals() {
  // 统一入口：已选楼层但未选房间时，自动补选首个房间，
  // 复用“点击房间后”的同一透明/高亮渲染分支。
  // 历史问题：只靠“楼层点击事件”补选时，某些时机（重建场景后）会错过触发。
  // 这里作为最终兜底，确保只要状态满足就会进入与点击空间相同的渲染逻辑。
  if (spaceEditEnabled.value && (!props.viewerOnly || props.enableTagEdit) && selectedFloorLevel.value !== null && !selectedMesh.value) {
    const fallback = rooms.find(mesh =>
      isSameFloorLevel(mesh.userData?.floorLevel, selectedFloorLevel.value)
    );
    if (fallback) {
      selectedMesh.value = fallback;
      selectedTemplateRoomId.value = fallback.userData.templateRoomId || null;
      selectedRoomName.value = fallback.userData.name || '';
      selectedRoomData.value = fallback.userData.customData || '';
      selectedRoomNameMovable.value = fallback.userData.roomNameMovable === true;
      selectedRoomHighlightPinned.value = false;
    }
  }

  const baseOpacity = normalizeOpacity(roomOpacity.value);
  const hasFloorSelection = selectedFloorLevel.value !== null;
  const shouldShowRoomSelection = !props.viewerOnly || props.enableTagEdit;
  const hasRoomSelection = shouldShowRoomSelection && !!selectedMesh.value;
  const emphasizeSelectedRoom = selectedRoomHighlightPinned.value && hasRoomSelection;

  floorGroups.forEach(group => {
    const isTargetFloor =
      !hasFloorSelection || isSameFloorLevel(group.userData.floorLevel, selectedFloorLevel.value);
    group.visible = isTargetFloor;

    group.traverse(obj => {
      if (obj.isMesh && obj.userData?.isRoom) {
        const isTargetMesh = obj === selectedMesh.value;
        // Keep the whole floor visible; only gently dim non-selected rooms.
        obj.visible = isTargetFloor;

        const floor = floors.value.find(item => isSameFloorLevel(item.level, obj.userData.floorLevel));
        const floorOpacity = normalizeOpacity(floor?.opacity, baseOpacity);
        let effectiveOpacity = floorOpacity;
        if (hasRoomSelection) {
          if (isTargetMesh) {
            effectiveOpacity = 1; // solid highlight for the picked space
          } else if (isTargetFloor) {
            effectiveOpacity = emphasizeSelectedRoom
              ? Math.max(floorOpacity * 0.2, 0.08)
              : Math.max(floorOpacity * 0.45, 0.1);
          } else {
            effectiveOpacity = emphasizeSelectedRoom
              ? Math.max(floorOpacity * 0.05, 0.03)
              : Math.max(floorOpacity * 0.1, 0.05);
          }
        } else if (hasFloorSelection) {
          effectiveOpacity = isTargetFloor ? floorOpacity : Math.max(floorOpacity * 0.15, 0.05);
        }

        const isTransparent = effectiveOpacity < 0.99;
        obj.material.opacity = effectiveOpacity;
        obj.material.transparent = isTransparent;
        obj.material.depthWrite = !isTransparent;
        obj.material.side = THREE.DoubleSide;
        obj.material.needsUpdate = true;

        obj.material.color.set(getStatusColor(obj.userData.statusId));
        if (obj.material?.emissive?.setHex) {
          obj.material.emissive.setHex(
            isTargetMesh ? (emphasizeSelectedRoom ? 0xf59e0b : 0x2563eb) : 0x000000
          );
          obj.material.emissiveIntensity = isTargetMesh ? (emphasizeSelectedRoom ? 0.8 : 0.35) : 0;
        }
      }

      if (obj.userData?.isRoomEdge) {
        const edgeVisible = isTargetFloor;
        obj.visible = edgeVisible;
        if (obj.material?.opacity !== undefined) {
          const isTargetEdge = obj.userData.roomUuid === selectedMesh.value?.uuid;
          obj.material.opacity = isTargetEdge
            ? emphasizeSelectedRoom
              ? 0.95
              : 0.35
            : emphasizeSelectedRoom
            ? 0.06
            : 0.12;
          if (obj.material?.color?.setHex) {
            obj.material.color.setHex(isTargetEdge && emphasizeSelectedRoom ? 0xf59e0b : 0x000000);
          }
        }
      }

      if (obj.userData?.isRoomLabel) {
        obj.visible = isTargetFloor;
        if (obj.material?.opacity !== undefined) {
          const isTargetLabel = obj.userData.roomUuid === selectedMesh.value?.uuid;
          obj.material.opacity = useBillboardRoomLabels.value
            ? 1
            : isTargetLabel
            ? 1
            : emphasizeSelectedRoom
            ? 0.3
            : 0.85;
        }
        if (obj.scale?.setScalar) {
          const isTargetLabel = obj.userData.roomUuid === selectedMesh.value?.uuid;
          obj.scale.setScalar(isTargetLabel && emphasizeSelectedRoom ? 1.18 : 1);
        }
      }
    });
  });
}

// 【交互 / 房间入口】点击房间后的统一入口：把房间信息同步到右侧属性面板。
function showPropertyPanel(mesh) {
  if (draggingRoomName.roomUuid && draggingRoomName.roomUuid !== mesh.uuid) {
    stopDraggingRoomName();
  }
  if (selectedMesh.value?.uuid !== mesh.uuid) {
    selectedRoomHighlightPinned.value = false;
  }
  selectedMesh.value = mesh;
  selectedFloorLevel.value = mesh.userData.floorLevel;
  const floor = floors.value.find(item => item.level === mesh.userData.floorLevel);
  selectedFloorCustomData.value = floor?.customData || '';
  selectedFloorOpacity.value = normalizeOpacity(floor?.opacity);
  selectedFloorViewLocked.value = resolveFloorViewLocked(mesh.userData.floorLevel);
  selectedFloorEditViewLocked.value = resolveFloorEditViewLocked(mesh.userData.floorLevel);
  validateFloorCustomData(selectedFloorCustomData.value.trim());
  selectedTemplateRoomId.value = mesh.userData.templateRoomId;
  selectedRoomName.value = mesh.userData.name || '';
  selectedRoomData.value = mesh.userData.customData || '';
  selectedGroupId.value = mesh.userData.groupId || groupTypes.value[0]?.key || 'group-a';
  selectedThickness.value = normalizeFloorThickness(mesh.userData.thickness);
  selectedShowLabelName.value = getRoomNameCheckboxValue(mesh);
  selectedRoomNameMovable.value = mesh.userData.roomNameMovable === true;
  validateCustomData(selectedRoomData.value.trim());
  const fallback = statusTypes.value[0]?.key || 'normal';
  selectedStatusId.value = statusTypes.value.some(status => status.key === mesh.userData.statusId)
    ? mesh.userData.statusId
    : fallback;
  mesh.userData.statusId = selectedStatusId.value;
  isPropertyPanelVisible.value = true;
  updateVisuals();
}

function hidePropertyPanel() {
  isPropertyPanelVisible.value = false;
}

function clearSelection() {
  clearSelectedRoomState();
  selectedFloorLevel.value = null;
  selectedFloorCustomData.value = '';
  selectedFloorCameraJson.value = '';
  selectedFloorOpacity.value = normalizeOpacity(roomOpacity.value);
  selectedFloorViewLocked.value = false;
  selectedFloorEditViewLocked.value = false;
  spaceEditEnabled.value = false;
  activeTagId.value = '';
  floorCustomDataError.value = '';
  hidePropertyPanel();
  stopDraggingRoomName();
  restoreGlobalCameraState();
  updateVisuals();
}

function isValidJsonText(value) {
  if (!value) return true;
  try {
    JSON.parse(value);
    return true;
  } catch (error) {
    return false;
  }
}

function validateCustomData(value) {
  const ok = isValidJsonText(value);
  customDataError.value = ok ? '' : 'JSON 格式错误';
  return ok;
}

function validateFloorCustomData(value) {
  const ok = isValidJsonText(value);
  floorCustomDataError.value = ok ? '' : 'JSON 格式错误';
  return ok;
}

function updateSelectedFloorCustomData() {
  if (!selectedFloorInfo.value) return;
  const value = selectedFloorCustomData.value.trim();
  if (!validateFloorCustomData(value)) return;
  const floor = floors.value.find(item => item.level === selectedFloorInfo.value.level);
  if (!floor) return;
  floor.customData = value;
}

function updateSelectedFloorOpacity() {
  if (!selectedFloorInfo.value) return;
  const floor = floors.value.find(item => item.level === selectedFloorInfo.value.level);
  if (!floor) return;
  floor.opacity = normalizeOpacity(selectedFloorOpacity.value);
  selectedFloorOpacity.value = floor.opacity;
  updateVisuals();
}

function updateSelectedFloorViewLocked() {
  if (!selectedFloorInfo.value) return;
  const floor = floors.value.find(item => item.level === selectedFloorInfo.value.level);
  if (!floor) return;
  floor.viewLocked = Boolean(selectedFloorViewLocked.value);
  applyViewLockState();
}

function updateSelectedFloorEditViewLocked() {
  if (!selectedFloorInfo.value) return;
  const floor = floors.value.find(item => item.level === selectedFloorInfo.value.level);
  if (!floor) return;
  floor.editViewLocked = Boolean(selectedFloorEditViewLocked.value);
  applyViewLockState();
}

function clearSelectedRoomState() {
  selectedMesh.value = null;
  selectedTemplateRoomId.value = null;
  selectedRoomName.value = '';
  selectedRoomData.value = '';
  selectedGroupId.value = groupTypes.value[0]?.key || 'group-a';
  selectedThickness.value = 0.5;
  selectedShowLabelName.value = true;
  selectedRoomNameMovable.value = false;
  selectedRoomHighlightPinned.value = false;
  customDataError.value = '';
}

function handleSpaceEditEnabledChange(value) {
  if (value) return;
  clearSelectedRoomState();
  hidePropertyPanel();
  stopDraggingRoomName();
  updateVisuals();
  updateRoomNameScreens();
}

function parseCustomData(value) {
  if (!value) return null;
  try {
    return JSON.parse(value);
  } catch (error) {
    return value;
  }
}

function tryApplyInitialFloorSelection() {
  if (initialFloorApplied.value) return;
  const desired = props.initialFloorLevel !== null ? Number(props.initialFloorLevel) : NaN;
  if (!Number.isFinite(desired) || desired <= 0) return;
  if (!floors.value.some(floor => floor.level === desired)) return;
  if (selectedFloorLevel.value === desired && !selectedMesh.value) {
    initialFloorApplied.value = true;
    return;
  }
  // 若该层已有视角（含默认视角），优先用已保存视角；否则再走自动聚焦。
  selectFloorByLevel(desired, { preferFit: !getFloorCameraState(desired) });
  initialFloorApplied.value = true;
}

function autoSelectFirstRoomIfNeeded() {
  // 为当前楼层自动挑选一个房间用于呈现透明/高亮效果，无需用户点击。
  // 注意：本函数只做“状态赋值”，真正视觉表现由 updateVisuals 统一处理。
  if (!spaceEditEnabled.value) return;
  if (!selectedFloorLevel.value || selectedMesh.value) return;
  const mesh = rooms.find(m => isSameFloorLevel(m.userData?.floorLevel, selectedFloorLevel.value));
  if (!mesh) return;
  selectedMesh.value = mesh;
  selectedTemplateRoomId.value = mesh.userData.templateRoomId;
  selectedRoomName.value = mesh.userData.name || '';
  selectedRoomData.value = mesh.userData.customData || '';
  selectedRoomNameMovable.value = mesh.userData.roomNameMovable === true;
  selectedRoomHighlightPinned.value = false;
  updateVisuals();
}

function scheduleAutoSelectRoom() {
  // 历史问题：createBuilding 后 rooms/floorGroups 可能尚未稳定，立即补选会拿不到 mesh。
  // 因此延迟到 nextTick + rAF 再执行一次补选。
  nextTick(() => {
    requestAnimationFrame(() => {
      autoSelectFirstRoomIfNeeded();
    });
  });
}

function showDialog(message, title = '提示') {
  dialogTitle.value = title;
  dialogMessage.value = message;
  dialogVisible.value = true;
}

function buildFloorInfo(level) {
  const floor = floors.value.find(item => item.level === level);
  if (!floor) {
    return { level };
  }
  return {
    level: floor.level,
    name: floor.name || `F${floor.level}`,
    templateId: floor.templateId,
    viewLocked: Boolean(floor.viewLocked),
    editViewLocked: Boolean(floor.editViewLocked),
  };
}

function logFloorClick(level) {
  const info = buildFloorInfo(level);
  console.log('Floor click:', info);
}

function logRoomClick(mesh) {
  const floorInfo = buildFloorInfo(mesh.userData.floorLevel);
  const roomInfo = {
    id: mesh.userData.id,
    name: mesh.userData.name || '',
    templateRoomId: mesh.userData.templateRoomId,
    statusId: mesh.userData.statusId,
    customData: parseCustomData(mesh.userData.customData),
  };
  console.log('[room-click]', { floor: floorInfo, room: roomInfo });
}

// 鼠标点击拾取逻辑（Raycaster）。
// 对 Three.js 新手说明：
// - Raycaster 会从相机发出一条“射线”，与场景物体求交。
// - 鼠标屏幕坐标需要映射到标准化设备坐标（NDC），范围是 [-1, 1]。
// - intersectObjects 返回按距离排序的交点列表。
// 标注优先：先看是否处于标注添加/拖拽状态；再执行房间拾取。
// 【交互 / 画布点击入口】统一处理画布点击：标注放置、标注拖动、房间拾取。
function onPointerDown(event) {
  if (!renderer || !camera || !raycaster) return;
  // 1) 计算鼠标在 canvas 中的相对位置
  const hitPoint = getHitPointOnSelectedFloor(event);
  // 标注添加/拖动优先
  if (canEditTags.value && selectedFloorLevel.value && hitPoint) {
    if (event.altKey && event.button === 0 && activeTagId.value) {
      if (copyActiveTagAt(hitPoint)) {
        return;
      }
    }
    if (addingTagMode.value) {
      placeTagAt(hitPoint);
      return;
    }
    if (draggingTag.id) {
      moveDraggingTag(hitPoint);
      stopDraggingTag();
      return;
    }
  }
  if (draggingRoomName.roomUuid && selectedFloorLevel.value && hitPoint) {
    moveDraggingRoomName(hitPoint);
    stopDraggingRoomName();
    return;
  }

  // 2) 屏幕坐标 -> NDC 坐标
  const { rect } = getCanvasRect(event);
  mouse.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
  mouse.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
  // 3) 从相机向鼠标方向发射射线
  raycaster.setFromCamera(mouse, camera);

  // 4) 只对可见房间进行拾取
  const selectableRooms = rooms.filter(mesh => mesh.visible);
  const hit = raycaster.intersectObjects(selectableRooms);
  // 5) 命中则选中房间，否则按规则隐藏面板
  if (hit.length > 0) {
    const picked = hit[0].object;
    if (props.viewerOnly) {
      logRoomClick(picked);
      updateVisuals();
      return;
    }
    if (spaceEditEnabled.value) {
      showPropertyPanel(picked);
    }
    logRoomClick(picked);
  } else if (!event.target.closest('.drawing-side-drawer')) {
    // Keep selection; use the "返回全部" button to clear.
    if (!selectedMesh.value && !selectedFloorLevel.value) {
      hidePropertyPanel();
    }
  }
  // 6) 更新高亮/透明等可视状态
  updateVisuals();
}

function onPointerMove(event) {
  if (draggingRoomName.roomUuid) {
    // 名称拖拽采用“点击平面落点”的交互，鼠标移动不应退出该模式。
    if (event.buttons === 0) return;
    const hitPoint = getHitPointOnSelectedFloor(event);
    if (hitPoint) moveDraggingRoomName(hitPoint);
    return;
  }
  if (canEditTags.value && draggingTag.id) {
    if (event.buttons === 0) {
      stopDraggingTag();
      return;
    }
    if (!draggingTag.moved && !draggingTag.force) {
      const dx = Number(event.clientX) - draggingTag.startX;
      const dy = Number(event.clientY) - draggingTag.startY;
      if (Math.hypot(dx, dy) < 4) return;
      draggingTag.moved = true;
    }
    const hitPoint = getHitPointOnSelectedFloor(event);
    if (hitPoint) {
      moveDraggingTag(hitPoint);
    }
  }
}

function onPointerUp(event) {
  if (draggingRoomName.roomUuid) {
    const hitPoint = getHitPointOnSelectedFloor(event);
    if (hitPoint) moveDraggingRoomName(hitPoint);
    stopDraggingRoomName();
  }
  if (draggingTag.id) {
    if (draggingTag.moved || draggingTag.force) {
      const hitPoint = getHitPointOnSelectedFloor(event);
      if (hitPoint) moveDraggingTag(hitPoint);
    }
    stopDraggingTag();
  }
}

function stopDraggingTag() {
  draggingTag.id = '';
  draggingTag.floor = null;
  draggingTag.pointerId = null;
  draggingTag.startX = 0;
  draggingTag.startY = 0;
  draggingTag.moved = false;
  draggingTag.force = false;
}

function stopDraggingRoomName() {
  draggingRoomName.roomUuid = '';
  draggingRoomName.floor = null;
  setControlsDragGuard(false);
}

// 【标注 / 点击】点击标注后激活选中态（编辑面板固定在右侧抽屉中，不再拉取设备详情）。
function handleTagClick(tag) {
  if (canUseTagHighlight()) {
    setActiveTag(tag);
  }
}

function normalizeTagId(tag) {
  if (!tag) return;
  const val = tag.id ? String(tag.id).trim() : '';
  if (val) {
    tag.id = val;
    return;
  }
  tag.id = `tag-${uuidv4()}`;
}

// 将 SVG 解析后的 2D 点集转换为 Three.js 可挤出的 Shape。
// 对 Three.js 新手说明：
// - Vector2 表示 2D 点（x,y），Shape 表示一个平面轮廓。
// - Shape 本质是“面”的外边界，holes 则是这个面里被挖空的区域。
// - 只有 Shape 才能被 ExtrudeGeometry 挤出成 3D 体。
// 【建模 / 2D->Shape】把单个房间二维轮廓转换成 THREE.Shape。
function buildShape(room) {
  // SVG 原始坐标通常是左上角为原点、Y 轴向下；
  // Three 的平面/俯视理解更接近“Y 向上”，这里先把 Y 取反，
  // 避免模板放进场景后与模板预览相比出现上下/左右感知颠倒。
  const toVector2 = p => new THREE.Vector2(p[0], -p[1]);
  // 外轮廓点：[[x,y], ...] -> Vector2[]
  const points = room.points.map(toVector2);
  const shape = new THREE.Shape(points);
  // 内洞：每个洞也是一个闭合路径
  (room.holes || []).forEach(hole => {
    const holePoints = hole.map(toVector2);
    shape.holes.push(new THREE.Path(holePoints));
  });
  return shape;
}

function buildRoomLabelTexture(text, subText = '', subStyle = {}) {
  const canvas = document.createElement('canvas');
  const context = canvas.getContext('2d');
  // 空间名称标签样式集中在这里，后续需要调整样式请优先修改以下常量。
  // subText 对应“标签扩展插槽”，可用于显示“装修中/占用中”等状态。
  const ROOM_LABEL_STYLE = {
    fontSize: 17,
    subFontSize: 12,
    paddingX: 11,
    paddingY: 7,
    font: '600 17px Inter, system-ui, sans-serif',
    subFont: '500 12px Inter, system-ui, sans-serif',
    // 空间名称样式：浅蓝底、深色字、白色文字描边。
    textColor: '#282A2E',
    subTextColor: '#282A2E',
    textStrokeColor: '#ffffff',
    textStrokeWidth: 1.8,
    backgroundColor: '#A4D3FF',
    borderColor: '#ffffff',
    borderWidth: 2,
    borderRadius: 8,
    lineGap: 4,
  };
  // 允许外部覆盖“插槽文字”的样式（颜色/字号/字体等）。
  // 用法示例：mesh.userData.labelExtraStyle = { color: '#f59e0b', fontSize: 16, fontWeight: 700 }
  const subTextStyle = {
    color: ROOM_LABEL_STYLE.subTextColor,
    fontSize: ROOM_LABEL_STYLE.subFontSize,
    fontWeight: 500,
    fontFamily: 'Inter, system-ui, sans-serif',
    ...subStyle,
  };
  context.font = ROOM_LABEL_STYLE.font;
  const textWidth = Math.ceil(context.measureText(text).width);
  let subTextWidth = 0;
  if (subText) {
    context.font = `${subTextStyle.fontWeight} ${subTextStyle.fontSize}px ${subTextStyle.fontFamily}`;
    subTextWidth = Math.ceil(context.measureText(subText).width);
  }

  canvas.width = Math.max(textWidth, subTextWidth) + ROOM_LABEL_STYLE.paddingX * 2;
  const textBlockHeight =
    ROOM_LABEL_STYLE.fontSize + (subText ? ROOM_LABEL_STYLE.lineGap + subTextStyle.fontSize : 0);
  canvas.height = textBlockHeight + ROOM_LABEL_STYLE.paddingY * 2;

  context.font = ROOM_LABEL_STYLE.font;
  context.fillStyle = ROOM_LABEL_STYLE.backgroundColor;
  context.strokeStyle = ROOM_LABEL_STYLE.borderColor;
  context.lineWidth = ROOM_LABEL_STYLE.borderWidth;
  const radius = ROOM_LABEL_STYLE.borderRadius;
  context.beginPath();
  context.moveTo(radius, 0);
  context.lineTo(canvas.width - radius, 0);
  context.quadraticCurveTo(canvas.width, 0, canvas.width, radius);
  context.lineTo(canvas.width, canvas.height - radius);
  context.quadraticCurveTo(canvas.width, canvas.height, canvas.width - radius, canvas.height);
  context.lineTo(radius, canvas.height);
  context.quadraticCurveTo(0, canvas.height, 0, canvas.height - radius);
  context.lineTo(0, radius);
  context.quadraticCurveTo(0, 0, radius, 0);
  context.closePath();
  context.fill();
  context.stroke();

  context.fillStyle = ROOM_LABEL_STYLE.textColor;
  context.strokeStyle = ROOM_LABEL_STYLE.textStrokeColor;
  context.lineWidth = ROOM_LABEL_STYLE.textStrokeWidth;
  context.lineJoin = 'round';
  context.textBaseline = 'top';
  const startY = ROOM_LABEL_STYLE.paddingY;
  context.font = ROOM_LABEL_STYLE.font;
  context.strokeText(text, ROOM_LABEL_STYLE.paddingX, startY);
  context.fillText(text, ROOM_LABEL_STYLE.paddingX, startY);
  if (subText) {
    context.font = `${subTextStyle.fontWeight} ${subTextStyle.fontSize}px ${subTextStyle.fontFamily}`;
    context.fillStyle = subTextStyle.color;
    context.strokeStyle = ROOM_LABEL_STYLE.textStrokeColor;
    context.lineWidth = Math.max(1.2, ROOM_LABEL_STYLE.textStrokeWidth - 0.4);
    context.strokeText(
      subText,
      ROOM_LABEL_STYLE.paddingX,
      startY + ROOM_LABEL_STYLE.fontSize + ROOM_LABEL_STYLE.lineGap
    );
    context.fillText(
      subText,
      ROOM_LABEL_STYLE.paddingX,
      startY + ROOM_LABEL_STYLE.fontSize + ROOM_LABEL_STYLE.lineGap
    );
  }

  const texture = new THREE.CanvasTexture(canvas);
  texture.needsUpdate = true;
  return {
    texture,
    width: canvas.width / ROOM_LABEL_SCALE,
    height: canvas.height / ROOM_LABEL_SCALE,
  };
}

function createRoomLabelMesh(text, subText = '', subStyle = {}) {
  const { texture, width, height } = buildRoomLabelTexture(text, subText, subStyle);
  const geometry = new THREE.PlaneGeometry(width, height);
  const material = new THREE.MeshBasicMaterial({
    map: texture,
    transparent: true,
    depthTest: false,
    depthWrite: false,
    side: THREE.DoubleSide,
  });
  const mesh = new THREE.Mesh(geometry, material);
  mesh.rotation.x = -Math.PI / 2;
  mesh.userData.isRoomLabel = true;
  return mesh;
}

function updateRoomLabelOrientation(entry) {
  if (!entry?.label) return;
  if (!camera || !useBillboardRoomLabels.value) {
    entry.label.rotation.set(-Math.PI / 2, 0, 0);
    return;
  }

  tempLabelCameraQuaternion.copy(camera.quaternion);
  if (entry.label.parent) {
    entry.label.parent.getWorldQuaternion(tempLabelParentQuaternion);
    tempLabelParentQuaternion.invert().multiply(tempLabelCameraQuaternion);
    entry.label.quaternion.copy(tempLabelParentQuaternion);
    return;
  }

  entry.label.quaternion.copy(tempLabelCameraQuaternion);
}

function shouldShowRoomName(mesh, safeText) {
  const roomEnabled = mesh.userData.showLabelName !== false && Boolean(safeText);
  if (!roomEnabled) return false;
  const pinnedVisible =
    mesh.userData.showLabelNamePinned === true && mesh.userData.showLabelName === true;
  const floorAllEnabled = getFloorShowAllRoomNameLabels(mesh.userData?.floorLevel);
  // 外部接管模式（楼层详情/运维看板）：
  // - 外部开关关闭：全部不显示
  // - 配置为“显示全部空间名称”：按 roomEnabled 展示（兼容你在编辑页开启“显示全部”的场景）
  // - 配置为“非全部显示”：只展示“已单独配置为显示名称”的空间
  if (useExternalRoomNameLabels.value) {
    if (!effectiveShowRoomNameLabels.value) return false;
    if (floorAllEnabled) return roomEnabled;
    return pinnedVisible;
  }
  // “整楼视角”优化：
  // 1) 浏览态（viewerOnly）始终不显示空间名，避免全楼标签噪音；
  // 2) 编辑态仅在选中楼层后，按全局开关显示该楼层全部空间名。
  if (forceHideRoomNameLabels.value) {
    if (props.viewerOnly) return false;
    if (selectedFloorLevel.value === null) return false;
    if (!isSameFloorLevel(mesh.userData?.floorLevel, selectedFloorLevel.value)) return false;
    return floorAllEnabled ? roomEnabled : pinnedVisible;
  }
  // 编辑页普通模式：只由“当前楼层显示全部”控制该层显示策略，不影响其他楼层。
  return floorAllEnabled ? roomEnabled : pinnedVisible;
}

function updateRoomLabel(mesh, text) {
  const entry = roomLabelEntries.get(mesh.uuid);
  if (!entry) return;
  const safeText = text || mesh.userData.templateRoomId || '空间';
  // labelExtra 是“标签插槽”字段，后续可由接口返回并赋值到 mesh.userData.labelExtra
  const extraText = mesh.userData.labelExtra || '';
  const showName = !useScreenSpaceRoomNameLabels.value && shouldShowRoomName(mesh, safeText);
  const showExtra =
    !useScreenSpaceRoomNameLabels.value &&
    mesh.userData.showLabelExtra !== false &&
    Boolean(extraText);
  if (!showName && !showExtra) {
    // 完全隐藏：避免只有底色的“黑块”
    entry.label.visible = false;
    return;
  }
  entry.label.visible = true;
  const primaryText = showName ? safeText : showExtra ? extraText : '';
  const secondaryText = showName && showExtra ? extraText : '';
  const extraStyle = mesh.userData.labelExtraStyle || {};
  const { texture, width, height } = buildRoomLabelTexture(primaryText, secondaryText, extraStyle);
  entry.label.material.map?.dispose();
  entry.label.material.map = texture;
  entry.label.material.needsUpdate = true;
  entry.label.geometry.dispose();
  entry.label.geometry = new THREE.PlaneGeometry(width, height);
  updateRoomLabelPosition(entry);
}

function refreshRoomLabel(mesh, text) {
  const entry = roomLabelEntries.get(mesh.uuid);
  const safeText = text || mesh.userData.templateRoomId || '空间';
  const extraText = mesh.userData.labelExtra || '';
  const showName = !useScreenSpaceRoomNameLabels.value && shouldShowRoomName(mesh, safeText);
  const showExtra =
    !useScreenSpaceRoomNameLabels.value &&
    mesh.userData.showLabelExtra !== false &&
    Boolean(extraText);
  if (!showName && !showExtra) {
    if (entry) {
      entry.label.geometry.dispose();
      entry.label.material.map?.dispose();
      entry.label.material.dispose();
      entry.label.parent?.remove(entry.label);
      roomLabelEntries.delete(mesh.uuid);
    }
    return;
  }
  if (entry) {
    updateRoomLabel(mesh, text);
    return;
  }
  ensureRoomLabel(mesh, text);
}

function ensureRoomLabel(mesh, text) {
  const safeText = text || mesh.userData.templateRoomId || '空间';
  if (roomLabelEntries.has(mesh.uuid)) {
    updateRoomLabel(mesh, safeText);
    return;
  }
  // labelExtra 是“标签插槽”字段，后续可由接口返回并赋值到 mesh.userData.labelExtra
  const extraText = mesh.userData.labelExtra || '';
  const showName = !useScreenSpaceRoomNameLabels.value && shouldShowRoomName(mesh, safeText);
  const showExtra =
    !useScreenSpaceRoomNameLabels.value &&
    mesh.userData.showLabelExtra !== false &&
    Boolean(extraText);
  if (!showName && !showExtra) return;
  const primaryText = showName ? safeText : showExtra ? extraText : '';
  const secondaryText = showName && showExtra ? extraText : '';
  const extraStyle = mesh.userData.labelExtraStyle || {};
  const label = createRoomLabelMesh(primaryText, secondaryText, extraStyle);
  label.userData.roomUuid = mesh.uuid;
  label.userData.floorLevel = mesh.userData.floorLevel;
  const entry = { mesh, label };
  roomLabelEntries.set(mesh.uuid, entry);
  mesh.parent?.add(label);
  updateRoomLabelPosition(entry);
}

function updateRoomLabelPosition(entry) {
  const mesh = entry.mesh;
  const parent = mesh.parent;
  if (!parent) return;
  const anchor = getRoomLabelAnchorWorld(mesh);
  if (!anchor) return;
  const offset = normalizeRoomNameOffset(mesh.userData?.roomNameOffset);
  const localTarget = parent.worldToLocal(anchor.clone());
  entry.label.position.set(
    localTarget.x + offset.x,
    localTarget.y + offset.y,
    localTarget.z + offset.z
  );
  updateRoomLabelOrientation(entry);
}

function setRoomNameOffset(mesh, offset) {
  if (!mesh) return;
  const safeOffset = normalizeRoomNameOffset(offset);
  mesh.userData.roomNameOffset = safeOffset;
  if (selectedTemplateRoomId.value && selectedMesh.value?.uuid === mesh.uuid) {
    const entry = ensureOverride(selectedFloorLevel.value, selectedTemplateRoomId.value);
    entry.roomNameOffset = safeOffset;
  } else if (mesh.userData?.floorLevel && mesh.userData?.templateRoomId) {
    const entry = ensureOverride(mesh.userData.floorLevel, mesh.userData.templateRoomId);
    entry.roomNameOffset = safeOffset;
  }
  const labelEntry = roomLabelEntries.get(mesh.uuid);
  if (labelEntry) {
    updateRoomLabelPosition(labelEntry);
  }
  updateRoomNameScreens();
}

function moveDraggingRoomName(point) {
  if (!draggingRoomName.roomUuid || !draggingRoomName.floor || !point) return;
  const mesh = rooms.find(item => item.uuid === draggingRoomName.roomUuid);
  if (!mesh) return;
  const anchor = getRoomLabelAnchorWorld(mesh);
  if (!anchor) return;
  setRoomNameOffset(mesh, {
    x: point.x - anchor.x,
    y: mesh.userData?.roomNameOffset?.y || 0,
    z: point.z - anchor.z,
  });
}

function updateAllRoomLabelPositions() {
  roomLabelEntries.forEach(entry => {
    updateRoomLabelPosition(entry);
  });
}

function updateAllRoomLabelOrientations() {
  roomLabelEntries.forEach(entry => {
    updateRoomLabelOrientation(entry);
  });
}

function clearRoomLabels() {
  roomLabelEntries.forEach(entry => {
    entry.label.geometry.dispose();
    entry.label.material.map?.dispose();
    entry.label.material.dispose();
    entry.label.parent?.remove(entry.label);
  });
  roomLabelEntries.clear();
  roomNameScreens.value = [];
}

// 生成整栋楼的 3D 场景（核心：把 SVG 的 2D 轮廓挤出为 3D）。
//
// 链路：
// 1) 后端把 SVG 平面图解析成 rooms / points / holes
// 2) 前端通过 loadTemplatesFromApi() 读取这些二维轮廓数据
// 3) createBuilding() 遍历每个 room，调用 buildShape(room)
// 4) 再用 ExtrudeGeometry 把二维 Shape “挤出”成带厚度的三维体块
// 【核心 / 建模主流程】根据模板、楼层、覆盖项重建整栋楼的 3D 场景。
function createBuilding() {
  if (!scene) return;
  // 重新构建整栋楼的三维场景：会清空房间/楼层 mesh 重新生成。
  // 注意：任何对 floorGroups/rooms 的直接修改都会在下一次 createBuilding 时被覆盖。
  // 可以把这里看成一次“重新编译”：
  // 模板二维轮廓 + 楼层配置 + 覆盖项 => 最终的 3D 场景对象。
  selectedMesh.value = null;
  selectedTemplateRoomId.value = null;
  hidePropertyPanel();
  stopDraggingRoomName();
  clearRoomLabels();
  floorGroups.forEach(group => scene.remove(group));
  floorGroups.length = 0;
  rooms.length = 0;

  // 楼层间距（层高，用于层与层之间的高度差）
  const layerGap = normalizeFloorGap(floorGap.value);
  const bbox = new THREE.Box3();

  floors.value.forEach(floor => {
    const extrudeDepth = normalizeFloorThickness(floorThickness.value);
    // 根据楼层选择的模板 ID 取模板数据
    const template = templates[floor.templateId];
    if (!template) return;

    // 每层一个 Three.js 组，便于整体上移/管理
    const group = new THREE.Group();
    group.userData = { floorLevel: floor.level };

    template.rooms.forEach((room, index) => {
      // 1) 计算模板房间标识与覆盖数据
      //    这里把“模板原始房间”与“当前楼层上的自定义覆盖项”合并：
      //    - 模板决定基础轮廓
      //    - override 决定当前楼层上该房间的名称/状态/厚度等个性化属性
      const templateRoomId = room.id || `room-${index + 1}`;
      const override = overrides[floor.level]?.[templateRoomId] || {};
      const statusId = override.statusId || statusTypes.value[0]?.key || 'normal';
      const groupId = override.groupId || groupTypes.value[0]?.key || 'group-a';
      const roomId = override.id || buildRoomId(floor.templateId, floor.level, index + 1);
      const roomName = override.name || room.name || templateRoomId;
      const customData = override.customData || '';
      const showLabelName = override.showLabelName !== undefined ? override.showLabelName : true;
      const showLabelNamePinned =
        override.showLabelNamePinned === true || override.showLabelName !== undefined;
      const showLabelExtra = override.showLabelExtra !== undefined ? override.showLabelExtra : true;
      const roomNameMovable = override.roomNameMovable === true;
      const roomNameOffset = normalizeRoomNameOffset(override.roomNameOffset);

      // 2) SVG 2D 轮廓 -> 3D 挤出几何体
      const thickness = normalizeFloorThickness(override.thickness ?? extrudeDepth);
      const geometry = new THREE.ExtrudeGeometry(buildShape(room), {
        depth: thickness,
        bevelEnabled: false,
      });
      // 3) 初始化材质（状态颜色 + 透明度）
      const initialOpacity = Math.min(1, Math.max(0.05, Number(roomOpacity.value) || 1));
      const material = new THREE.MeshPhongMaterial({
        color: getStatusColor(statusId),
        transparent: initialOpacity < 0.99,
        opacity: initialOpacity,
        depthWrite: initialOpacity >= 0.99,
        side: THREE.DoubleSide,
      });
      // 4) 生成房间 Mesh，并旋转到 XZ 平面
      //    ExtrudeGeometry 默认沿局部 +Z 挤出。
      //    但在楼宇场景里，我们希望“平面图铺在 XZ 平面上，高度走 Y 轴”，
      //    因此这里绕 X 轴旋转 -90 度，把模型摆正。
      const mesh = new THREE.Mesh(geometry, material);
      mesh.rotation.x = -Math.PI / 2;
      mesh.userData = {
        id: roomId,
        floorLevel: floor.level,
        floorOpacity: normalizeOpacity(floor.opacity),
        statusId,
        groupId,
        templateRoomId,
        thickness,
        isRoom: true,
        name: roomName,
        customData,
        showLabelName,
        showLabelNamePinned,
        showLabelExtra,
        roomNameMovable,
        roomNameOffset,
      };

      // 5) 加入楼层组，并记录到全局房间列表
      //    后续点击拾取、属性面板、透明高亮，都是基于 rooms 数组做的。
      group.add(mesh);
      rooms.push(mesh);
      // 6) 生成并挂载房间名称标签
      refreshRoomLabel(mesh, roomName);

      // 7) 生成轮廓线（视觉增强）
      const edges = new THREE.LineSegments(
        new THREE.EdgesGeometry(geometry),
        new THREE.LineBasicMaterial({ color: 0x000000, opacity: 0.1, transparent: true })
      );
      edges.rotation.x = -Math.PI / 2;
      edges.userData.isRoomEdge = true;
      edges.userData.roomUuid = mesh.uuid;
      edges.userData.floorLevel = floor.level;
      group.add(edges);
    });

    // 8) 按层号把整层上移（堆叠成多层楼）
    group.position.y = (floor.level - 1) * layerGap;
    scene.add(group);
    floorGroups.push(group);
    bbox.expandByObject(group);
  });

  // 9) 统一居中楼体，并更新相机目标点
  //    因为不同模板/楼层数量会导致整体范围变化，
  //    所以这里每次重建后都重新计算包围盒，把整栋楼挪回视野中心附近。
  if (!bbox.isEmpty()) {
    const center = new THREE.Vector3();
    bbox.getCenter(center);
    floorGroups.forEach(group => {
      group.position.x -= center.x;
      group.position.z -= center.z;
    });
    const recenteredBox = new THREE.Box3();
    floorGroups.forEach(group => recenteredBox.expandByObject(group));
    if (controls) {
      // 新增/删除楼层后，楼体整体包围盒会变化（尤其 Y 方向）。
      // 这里统一刷新相机目标，避免“楼体位置更新了但视角目标还停留在旧位置”。
      // - 已选楼层：优先恢复该楼层已保存视角；无保存记录时再默认聚焦。
      // - 未选楼层：聚焦整栋楼中心。
      if (selectedFloorLevel.value !== null) {
        const selectedGroupExists = floorGroups.some(group =>
          isSameFloorLevel(group.userData?.floorLevel, selectedFloorLevel.value)
        );
        if (selectedGroupExists) {
          focusOnFloorLevel(selectedFloorLevel.value);
        } else {
          focusCameraToBox(recenteredBox, {
            fitView: true,
            targetYOffsetRatio: 0,
            targetYOffsetMinRatio: 0,
            padding: 1.12,
          });
        }
      } else {
        // 大楼详情（viewerOnly）优先保证“整楼居中”，不复用历史偏移视角。
        if (props.viewerOnly) {
          focusCameraToBox(recenteredBox, {
            fitView: true,
            targetYOffsetRatio: 0,
            targetYOffsetMinRatio: 0,
            padding: 1.12,
          });
          globalCameraState.value = captureCurrentCameraState();
        } else {
          const restored = restoreGlobalCameraState();
          if (!restored) {
            focusCameraToBox(recenteredBox, {
              fitView: true,
              targetYOffsetRatio: 0,
              targetYOffsetMinRatio: 0,
              padding: 1.12,
            });
          } else {
            const center = new THREE.Vector3();
            recenteredBox.getCenter(center);
            // 编辑态保留用户视角方向/距离，但把视角中心跟随整栋楼高度变化。
            alignCameraToCenterY(center.y);
          }
        }
      }
    }
  }
  // 10) 标注位置与可视效果更新
  updateAllRoomLabelPositions();
  updateVisuals();
  updateTagScreens();
  updateRoomNameScreens();
  tryApplyInitialFloorSelection();
  scheduleAutoSelectRoom();
}

function exportJson() {
  if (!validateAllCustomData()) return;
  const payload = buildConfigPayload();
  const data = {
    version: 1,
    floorGap: floorGap.value,
    floorThickness: floorThickness.value,
    roomOpacity: roomOpacity.value,
    showRoomNameLabels: showRoomNameLabels.value,
    viewScale: viewScale.value,
    cameraState: payload.cameraState || null,
    floorCameraStates: payload.floorCameraStates || {},
    floors: serializeFloors(),
    statuses: statusTypes.value,
    groups: groupTypes.value,
    overrides: JSON.parse(JSON.stringify(overrides)),
  };
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = 'floor-config.json';
  link.click();
  URL.revokeObjectURL(url);
}

function exportGltf() {
  if (!scene) return;
  ensureStatusKeys();
  normalizeStatusIds();
  if (!validateAllCustomData()) return;

  const exportRoot = new THREE.Group();
  exportRoot.name = buildingName.value || props.buildingId || 'building';
  exportRoot.userData = {
    exportedAt: new Date().toISOString(),
    buildingId: props.buildingId || '',
    buildingName: buildingName.value || '',
    config: buildConfigPayload(),
  };

  // Export only room meshes (no helper edges / labels), but keep floor grouping and transforms.
  floors.value.forEach(floor => {
    const srcGroup = floorGroups.find(g => g.userData?.floorLevel === floor.level);
    if (!srcGroup) return;

    const floorGroup = new THREE.Group();
    floorGroup.name = floor.name ? `${floor.name}` : `F${floor.level}`;
    floorGroup.position.copy(srcGroup.position);
    floorGroup.rotation.copy(srcGroup.rotation);
    floorGroup.scale.copy(srcGroup.scale);
    floorGroup.visible = true;
    floorGroup.userData = {
      floorLevel: floor.level,
      name: floor.name || `F${floor.level}`,
      templateId: floor.templateId || '',
      customData: typeof floor.customData === 'string' ? floor.customData : '',
    };

    srcGroup.traverse(obj => {
      if (!obj?.isMesh) return;
      if (!obj.userData?.isRoom) return;
      const mesh = obj;
      const cloned = mesh.clone(false);
      cloned.geometry = mesh.geometry;
      cloned.material = mesh.material;
      cloned.position.copy(mesh.position);
      cloned.rotation.copy(mesh.rotation);
      cloned.scale.copy(mesh.scale);
      cloned.visible = true;
      cloned.name = mesh.userData?.name || mesh.userData?.id || mesh.name || 'room';
      try {
        cloned.userData = JSON.parse(JSON.stringify(mesh.userData || {}));
      } catch {
        cloned.userData = { ...(mesh.userData || {}) };
      }
      floorGroup.add(cloned);
    });

    exportRoot.add(floorGroup);
  });

  const exporter = new GLTFExporter();
  exporter.parse(
    exportRoot,
    result => {
      const blob =
        result instanceof ArrayBuffer
          ? new Blob([result], { type: 'model/gltf-binary' })
          : new Blob([JSON.stringify(result, null, 2)], { type: 'model/gltf+json' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `${props.buildingId || 'building'}.glb`;
      link.click();
      URL.revokeObjectURL(url);
    },
    error => {
      console.error('GLTF export error:', error);
      showDialog('导出 GLTF 失败');
    },
    { binary: true, onlyVisible: false }
  );
}

function handlePreviewUpdate() {
  ensureStatusKeys();
  normalizeStatusIds();
  if (!validateAllCustomData()) return;
  createBuilding();
}

// 【保存 / 配置序列化】把当前编辑器状态整理成可发给后端的配置 JSON。
function buildConfigPayload() {
  // 序列化当前场景到可存储 JSON：模板只保存楼层上的 templateId，轮廓数据来自全局模板接口。
  ensureAllFloorsHaveCameraStates();
  const currentCameraState = captureCurrentCameraState();
  const nextGlobalCameraState =
    cloneCameraState(globalCameraState.value) || cloneCameraState(currentCameraState);
  const nextFloorCameraStates = {};
  Object.entries(floorCameraStates).forEach(([level, state]) => {
    const cloned = cloneCameraState(state);
    if (cloned) nextFloorCameraStates[level] = cloned;
  });
  // 点击保存时，如果当前正在查看某层，则优先把“当前相机”写入该层视角；
  // 如果当前是整楼视角，则刷新整楼视角。
  if (selectedFloorLevel.value !== null) {
    const levelKey = String(Number(selectedFloorLevel.value));
    const clonedCurrent = cloneCameraState(currentCameraState);
    if (levelKey && levelKey !== 'NaN' && clonedCurrent) {
      nextFloorCameraStates[levelKey] = clonedCurrent;
    }
  } else if (currentCameraState) {
    const clonedCurrent = cloneCameraState(currentCameraState);
    if (clonedCurrent) {
      globalCameraState.value = clonedCurrent;
    }
  }
  return {
    version: 1,
    floorGap: floorGap.value,
    floorThickness: floorThickness.value,
    roomOpacity: roomOpacity.value,
    showRoomNameLabels: showRoomNameLabels.value,
    viewScale: viewScale.value,
    cameraState: nextGlobalCameraState,
    floorCameraStates: nextFloorCameraStates,
    floors: serializeFloors(),
    statuses: statusTypes.value,
    groups: groupTypes.value,
    overrides: JSON.parse(JSON.stringify(overrides)),
  };
}

function buildUnsavedSnapshot() {
  // 脏检查不包含视角数据（整楼 + 楼层），避免仅旋转/缩放视角就触发“未保存”提示。
  const payload = buildConfigPayload();
  const { cameraState, floorCameraStates: ignoredFloorCameraStates, ...rest } = payload;
  return JSON.stringify(rest);
}

function markConfigSaved() {
  savedConfigSnapshot.value = buildUnsavedSnapshot();
  unsavedTrackingReady.value = true;
}

function hasUnsavedChanges() {
  if (!unsavedTrackingReady.value) return false;
  return buildUnsavedSnapshot() !== savedConfigSnapshot.value;
}

async function saveBuildingConfig(options = {}) {
  const { notify = true } = options;
  if (!props.buildingId) return false;
  ensureStatusKeys();
  normalizeStatusIds();
  if (!validateAllCustomData()) return false;
  try {
    await updateBuildingConfig(props.buildingId, buildConfigPayload());
    markConfigSaved();
    if (notify) showDialog('保存成功');
    return true;
  } catch (error) {
    if (notify) showDialog('保存失败');
    return false;
  }
}

function validateAllCustomData() {
  if (!validateCustomData(selectedRoomData.value.trim())) {
    showDialog('自定义对象 JSON 格式错误，请修正后再导出。');
    return false;
  }
  let invalidFloorCount = 0;
  floors.value.forEach(floor => {
    const value = typeof floor.customData === 'string' ? floor.customData : '';
    if (value && !isValidJsonText(value)) invalidFloorCount += 1;
  });
  if (invalidFloorCount > 0) {
    showDialog(`存在 ${invalidFloorCount} 条楼层自定义 JSON 格式错误，请修正后再导出。`);
    return false;
  }
  let invalidCount = 0;
  Object.values(overrides).forEach(floorOverrides => {
    if (!floorOverrides) return;
    Object.values(floorOverrides).forEach(entry => {
      if (!entry) return;
      if (entry.customData && !isValidJsonText(entry.customData)) {
        invalidCount += 1;
      }
    });
  });
  if (invalidCount > 0) {
    showDialog(`存在 ${invalidCount} 条自定义对象 JSON 格式错误，请修正后再导出。`);
    return false;
  }
  return true;
}

// 【恢复 / 配置回放】把后端保存的配置完整回放到当前编辑器。
function applyConfig(data) {
  // 应用导入的 JSON 配置到当前编辑器状态。
  // 步骤：
  // 1) 校验数据结构
  // 2) 载入状态定义、全局参数（层间距/透明度）
  // 3) 载入模板与楼层数据
  // 4) 载入 overrides（每层/每房间自定义覆盖项）与楼层标注
  // 5) 重置选中状态并重建 3D 场景
  if (!data || typeof data !== 'object') {
    showDialog('JSON 结构不正确');
    return;
  }

  // 1) 状态定义
  if (Array.isArray(data.statuses) && data.statuses.length > 0) {
    statusTypes.value = data.statuses.map(status => ({
      key: status.key || status.id || '',
      name: status.name || '',
      color: status.color || '#94a3b8',
    }));
  }

  // 1.1) 分组定义
  if (Array.isArray(data.groups) && data.groups.length > 0) {
    groupTypes.value = data.groups.map(group => ({
      key: group.key || group.id || '',
      name: group.name || '',
      color: group.color || '#a78bfa',
    }));
  }

  // 2) 全局参数
  if (data.floorGap !== undefined) {
    floorGap.value = normalizeFloorGap(data.floorGap);
  }

  if (data.floorThickness !== undefined) {
    floorThickness.value = normalizeFloorThickness(data.floorThickness);
  } else if (Array.isArray(data.floors) && data.floors.length > 0) {
    floorThickness.value = normalizeFloorThickness(
      data.floors[0]?.thickness ?? floorThickness.value
    );
  }

  if (data.roomOpacity !== undefined) {
    roomOpacity.value = Number(data.roomOpacity) || roomOpacity.value;
  }

  // 规则优先级：
  // 1) viewerOnly 且非标注编辑态：默认不显示
  // 2) 其余场景：按配置值恢复
  // forceHideRoomNameLabels 不在此处强制改值，它在 shouldShowRoomName() 中决定“显示范围”。
  if (props.viewerOnly && !props.enableTagEdit && !useExternalRoomNameLabels.value) {
    showRoomNameLabels.value = false;
  } else if (data.showRoomNameLabels !== undefined) {
    showRoomNameLabels.value = Boolean(data.showRoomNameLabels);
  }

  if (data.viewScale !== undefined) {
    viewScale.value = Number(data.viewScale) || viewScale.value;
    applyViewScale();
  }

  // 清空旧标注
  Object.keys(tagsByFloor).forEach(k => delete tagsByFloor[k]);
  stopDraggingRoomName();

  // 相机视角恢复：
  // - cameraState：整楼视角
  // - floorCameraStates：每层独立视角
  globalCameraState.value = cloneCameraState(data.cameraState) || captureCurrentCameraState();
  Object.keys(floorCameraStates).forEach(key => delete floorCameraStates[key]);
  if (data.floorCameraStates && typeof data.floorCameraStates === 'object') {
    Object.entries(data.floorCameraStates).forEach(([level, state]) => {
      const numericLevel = Number(level);
      if (!Number.isFinite(numericLevel)) return;
      setFloorCameraState(numericLevel, state);
    });
  }
  if (globalCameraState.value) {
    applyCameraState(globalCameraState.value);
  }

  // 3) 兼容老数据：历史 config.templates 只作为全局模板缺失时的兜底，不覆盖最新模板库。
  mergeLegacyTemplates(data.templates);
  ensureDefaultTemplate();

  let invalidFloorCustomDataCount = 0;
  // 4) 楼层数据（如无 floors 退回 floorCount）
  if (Array.isArray(data.floors) && data.floors.length > 0) {
    const usedLevels = new Set();
    floors.value = data.floors.map((floor, index) => {
      let level = Number(floor.level || index + 1);
      if (!Number.isFinite(level) || level <= 0) level = index + 1;
      while (usedLevels.has(level)) level += 1;
      usedLevels.add(level);
      let customData = '';
      if (floor.customData !== undefined && floor.customData !== null) {
        if (typeof floor.customData === 'string') {
          customData = floor.customData;
        } else {
          customData = JSON.stringify(floor.customData, null, 2);
        }
        if (!isValidJsonText(customData)) {
          invalidFloorCustomDataCount += 1;
          customData = '';
        }
      }
      return {
        level,
        templateId: floor.templateId || '',
        name: floor.name || `F${level}`,
        thickness: normalizeFloorThickness(floorThickness.value),
        opacity:
          floor.opacity !== undefined
            ? normalizeOpacity(floor.opacity)
            : normalizeOpacity(roomOpacity.value),
        showAllRoomNameLabels:
          floor.showAllRoomNameLabels !== undefined
            ? Boolean(floor.showAllRoomNameLabels)
            : Boolean(data.showRoomNameLabels),
        viewLocked: Boolean(floor.viewLocked),
        editViewLocked: Boolean(floor.editViewLocked),
        customData,
        tags: Array.isArray(floor.tags) ? floor.tags : [],
      };
    });
    syncAllFloorThickness(floorThickness.value);
    floorCount.value = floors.value.length;
    // 恢复楼层标注
    // 迁移说明：历史标签可能携带 deviceId/deviceName 等设备绑定字段，
    // 解耦后统一丢弃设备字段，仅保留自定义标注语义（label 兜底自旧 deviceName）。
    floors.value.forEach(floor => {
      const level = floor.level;
      const list = Array.isArray(floor.tags) ? floor.tags : [];
      tagsByFloor[level] = list
        .map((tag, idx) => {
          const labelSource =
            tag.label || tag.customLabel || tag.deviceName || tag.deviceTypeName || '';
          const customDataSource =
            typeof tag.customData === 'string'
              ? tag.customData
              : tag.customData
              ? JSON.stringify(tag.customData, null, 2)
              : typeof tag.customJson === 'string'
              ? tag.customJson
              : '';
          return {
            id: tag.id || `tag-${level}-${idx + 1}`,
            label: labelSource || '标注',
            statusId: tag.statusId || statusTypes.value[0]?.key || 'normal',
            groupId: tag.groupId || '',
            customData: customDataSource,
            showLabelName: tag.showLabelName === true,
            locked: tag.locked === undefined ? false : !!tag.locked,
            position:
              tag.position && typeof tag.position === 'object'
                ? {
                    x: Number(tag.position.x) || 0,
                    y: Number(tag.position.y) || 0,
                    z: Number(tag.position.z) || getFloorHeight(level),
                  }
                : { x: 0, y: getFloorHeight(level), z: 0 },
          };
        })
        .filter(t => t && t.id);
    });
  } else if (typeof data.floorCount === 'number') {
    floorCount.value = data.floorCount;
    syncFloors(data.floorCount);
  }
  // [默认楼层视角补齐] 历史数据若缺少 floorCameraStates，自动按默认常量补齐。
  ensureAllFloorsHaveCameraStates();

  // 5) 覆盖项（override）与自定义属性
  Object.keys(overrides).forEach(key => delete overrides[key]);
  let invalidCustomDataCount = 0;
  if (data.overrides && typeof data.overrides === 'object') {
    Object.entries(data.overrides).forEach(([level, value]) => {
      if (!value || typeof value !== 'object') return;
      const safeOverrides = {};
      Object.entries(value).forEach(([roomId, entry]) => {
        if (!entry || typeof entry !== 'object') return;
        const safeEntry = { ...entry };
        if (safeEntry.customData !== undefined && safeEntry.customData !== null) {
          if (typeof safeEntry.customData !== 'string') {
            safeEntry.customData = JSON.stringify(safeEntry.customData, null, 2);
          }
          if (!isValidJsonText(safeEntry.customData)) {
            invalidCustomDataCount += 1;
            safeEntry.customData = '';
          }
        }
        // 解耦处理：历史数据可能存在 spaceMode='bind' 的空间绑定，
        // 现已只保留自定义空间语义，统一转回自定义名称。
        if (safeEntry.spaceMode === 'bind' || (safeEntry.id && !safeEntry.name)) {
          safeEntry.spaceMode = 'custom';
          safeEntry.name = safeEntry.name || safeEntry.customSpaceName || safeEntry.id;
        }
        delete safeEntry.id;
        delete safeEntry.customSpaceName;
        delete safeEntry.spaceMode;
        safeEntry.roomNameMovable = safeEntry.roomNameMovable === true;
        safeEntry.roomNameOffset = normalizeRoomNameOffset(safeEntry.roomNameOffset);
        safeOverrides[roomId] = safeEntry;
      });
      overrides[level] = safeOverrides;
    });
  }

  // 6) 状态与视图重置
  selectedMesh.value = null;
  selectedTemplateRoomId.value = null;
  selectedRoomHighlightPinned.value = false;
  selectedStatusId.value = statusTypes.value[0]?.key || 'normal';
  selectedGroupId.value = groupTypes.value[0]?.key || 'group-a';
  hidePropertyPanel();
  normalizeStatusIds();
  normalizeGroupIds();
  // 7) 重新生成 3D 楼体
  createBuilding();
  if (invalidFloorCustomDataCount > 0 || invalidCustomDataCount > 0) {
    const parts = [];
    if (invalidFloorCustomDataCount > 0) {
      parts.push(
        `导入数据中有 ${invalidFloorCustomDataCount} 条楼层自定义对象不是合法 JSON，已清空。`
      );
    }
    if (invalidCustomDataCount > 0) {
      parts.push(`导入数据中有 ${invalidCustomDataCount} 条空间自定义对象不是合法 JSON，已清空。`);
    }
    showDialog(parts.join('\n'));
  }
}

function handleJsonUpload(event) {
  const file = event.target.files[0];
  if (!file) return;
  jsonSelectedFile.value = file;
  jsonSelectedFileName.value = file.name;
}

function confirmJsonUpload() {
  const file = jsonSelectedFile.value;
  if (!file) {
    showDialog('请选择 JSON 文件');
    return;
  }
  if (floors.value.length > 0) {
    showDialog('仅在楼层为空时可导入配置。');
    return;
  }
  uploadJsonConfig(file)
    .then(res => fetchConfigById(res?.id))
    .then(data => applyConfig(data))
    .then(() => {
      jsonUploadVisible.value = false;
      jsonSelectedFile.value = null;
      jsonSelectedFileName.value = '';
      if (jsonInput.value) {
        jsonInput.value.value = '';
      }
    })
    .catch(() => {
      showDialog('JSON 导入失败');
    });
}

function getRendererViewportSize() {
  const host = canvasContainer.value;
  const width = host?.clientWidth || window.innerWidth;
  const height = host?.clientHeight || window.innerHeight;
  return {
    width: Math.max(1, Math.floor(width)),
    height: Math.max(1, Math.floor(height)),
  };
}

function getOverlayProjectionRect() {
  const canvasRect = renderer?.domElement?.getBoundingClientRect?.();
  if (!canvasRect) {
    return { width: 0, height: 0, offsetX: 0, offsetY: 0 };
  }
  const hostRect = canvasContainer.value?.getBoundingClientRect?.() || canvasRect;
  return {
    width: canvasRect.width,
    height: canvasRect.height,
    offsetX: canvasRect.left - hostRect.left,
    offsetY: canvasRect.top - hostRect.top,
  };
}

function onWindowResize() {
  if (!camera || !renderer) return;
  const { width, height } = getRendererViewportSize();
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  renderer.setSize(width, height);
  updateTagScreens();
  updateRoomNameScreens();
}

function getCanvasRect(event) {
  const rect = renderer.domElement.getBoundingClientRect();
  return { rect };
}

function getHitPointOnSelectedFloor(event) {
  if (!selectedFloorLevel.value) return null;
  const { rect } = getCanvasRect(event);
  mouse.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
  mouse.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
  raycaster.setFromCamera(mouse, camera);
  const planeY = getFloorHeight(selectedFloorLevel.value);
  const plane = new THREE.Plane(new THREE.Vector3(0, 1, 0), -planeY);
  const hitPoint = new THREE.Vector3();
  const ok = raycaster.ray.intersectPlane(plane, hitPoint);
  return ok ? hitPoint : null;
}

// 渲染循环（requestAnimationFrame）。
// 对 Three.js 新手说明：
// - 每一帧都需要调用 renderer.render(scene, camera) 才会看到更新。
// - controls.update() 让惯性阻尼生效（enableDamping 时必须调用）。
function animate() {
  animationId = requestAnimationFrame(animate);
  if (controls) controls.update();
  updateAllRoomLabelOrientations();
  if (canRenderTags.value) {
    updateTagScreens();
  }
  updateRoomNameScreens();
  if (renderer && scene && camera) renderer.render(scene, camera);
}

function initThree() {
  // 初始化 Three.js 场景、相机、渲染器与控制器。
  // 对 Three.js 新手说明：
  // - Scene：场景容器，所有物体都挂在里面。
  // - Camera：相机，决定从哪个角度看场景。
  // - Renderer：渲染器，把 3D 画面绘制到 canvas。
  // - Controls：轨道控制器，让用户可以拖拽/缩放视角。
  scene = new THREE.Scene();
  // 设置场景背景颜色（浅灰蓝）
  scene.background = new THREE.Color(0xf8fafc);

  // 透视相机：参数依次是视角、宽高比、近裁剪、远裁剪
  const { width, height } = getRendererViewportSize();
  camera = new THREE.PerspectiveCamera(45, width / height, 1, 5000);
  // 设置相机初始位置（x,y,z）
  camera.position.set(180, 180, 250);

  // WebGL 渲染器：antialias 抗锯齿，alpha 允许透明背景
  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setSize(width, height);
  renderer.setPixelRatio(window.devicePixelRatio);
  canvasContainer.value.appendChild(renderer.domElement);

  // 轨道控制器：允许鼠标旋转/平移/缩放
  controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.addEventListener('change', onControlsChange);

  // 环境光：提供整体均匀的基础光照
  scene.add(new THREE.AmbientLight(0xffffff, 0.8));
  // 平行光：模拟太阳光，提供方向性阴影与高光
  const dirLight = new THREE.DirectionalLight(0xffffff, 0.5);
  dirLight.position.set(50, 200, 100);
  scene.add(dirLight);

  // 射线投射器：用于鼠标点击拾取 3D 物体
  raycaster = new THREE.Raycaster();
  // 鼠标位置（标准化到 -1 ~ 1 范围）
  mouse = new THREE.Vector2();

  // 窗口变化时更新相机与渲染器尺寸
  window.addEventListener('resize', onWindowResize);
  window.addEventListener('pointerup', onPointerUp);
  window.addEventListener('pointermove', onPointerMove);

  // 运维看板等复杂布局里，容器尺寸可能与 window 不同步；监听容器自身尺寸变化。
  if (typeof ResizeObserver !== 'undefined' && canvasContainer.value) {
    containerResizeObserver = new ResizeObserver(() => onWindowResize());
    containerResizeObserver.observe(canvasContainer.value);
  }
  // 监听点击事件，完成房间选中
  renderer.domElement.addEventListener('pointerdown', onPointerDown);
  renderer.domElement.addEventListener('pointermove', onPointerMove);
  renderer.domElement.addEventListener('pointerup', onPointerUp);

  // 根据当前数据生成楼体，并启动渲染循环
  createBuilding();
  // 初始化记录整楼视角，作为后续“返回整楼”与保存基线。
  globalCameraState.value = captureCurrentCameraState();
  applyViewLockState();
  animate();
}

onBeforeRouteLeave(async (to, from, next) => {
  if (props.viewerOnly || !props.buildingId || !hasUnsavedChanges()) {
    next();
    return;
  }

  try {
    await ElMessageBox.confirm('当前修改尚未保存。', '离开前确认', {
      type: 'warning',
      confirmButtonText: '保存并继续',
      cancelButtonText: '直接离开',
      distinguishCancelAndClose: true,
      closeOnClickModal: false,
      closeOnPressEscape: false,
    });

    const ok = await saveBuildingConfig({ notify: false });
    if (!ok) {
      showDialog('保存失败，已取消跳转');
      next(false);
      return;
    }
    next();
  } catch (action) {
    if (action === 'cancel') {
      // 用户选择“直接离开”：放弃未保存改动并继续跳转
      next();
      return;
    }
    // 关闭弹窗或其他异常：取消跳转
    next(false);
  }
});

onMounted(async () => {
  ensureDefaultTemplate();
  initFloors();
  initThree();
  await nextTick();
  onWindowResize();
  await loadTemplatesFromApi();
  await loadBuildingConfig();
  // 初始化完成后记录“已保存快照”，避免初始异步加载被误判为未保存。
  markConfigSaved();
});

onBeforeUnmount(() => {
  window.removeEventListener('resize', onWindowResize);
  window.removeEventListener('pointerup', onPointerUp);
  window.removeEventListener('pointermove', onPointerMove);
  if (containerResizeObserver) {
    containerResizeObserver.disconnect();
    containerResizeObserver = null;
  }
  if (renderer?.domElement) {
    renderer.domElement.removeEventListener('pointerdown', onPointerDown);
    renderer.domElement.removeEventListener('pointermove', onPointerMove);
    renderer.domElement.removeEventListener('pointerup', onPointerUp);
    renderer.domElement.remove();
  }
  controls?.removeEventListener?.('change', onControlsChange);
  clearRoomLabels();
  if (animationId) {
    cancelAnimationFrame(animationId);
  }
  floorGroups.length = 0;
  rooms.length = 0;
  renderer?.dispose();
});
</script>

<style scoped>
/* ---------- 面板：标注操作卡片 ---------- */

.tag-operation-panel {
  box-sizing: border-box;
  background: var(--fp-surface);
  border: 1px solid var(--fp-border);
  border-radius: var(--fp-radius-lg);
  box-shadow: var(--fp-shadow-sm);
}

/* ---------- 弹层：侧边抽屉（覆盖 Element Plus drawer 全局类） ---------- */

:global(.drawing-side-drawer) {
  top: 0;
  bottom: 0;
  height: 100%;
  background: rgba(255, 255, 255, 0.96);
  backdrop-filter: blur(16px);
  box-shadow: 10px 0 30px rgba(15, 23, 42, 0.04);
  pointer-events: auto;
}

:global(.drawing-right-drawer) {
  box-shadow: -10px 0 30px rgba(15, 23, 42, 0.04);
}

/* 抽屉内长文本换行 */
:global(.drawing-side-drawer .el-checkbox) {
  align-items: flex-start;
  height: auto;
  min-height: 24px;
  white-space: normal;
}

:global(.drawing-side-drawer .el-checkbox__input) {
  padding-top: 3px;
}

:global(.drawing-side-drawer .el-checkbox__label) {
  min-width: 0;
  white-space: normal;
  overflow-wrap: anywhere;
  word-break: break-word;
  line-height: 1.35;
}

:global(.drawing-side-drawer .el-button > span) {
  min-width: 0;
  white-space: normal;
  overflow-wrap: anywhere;
  line-height: 1.3;
}
</style>
