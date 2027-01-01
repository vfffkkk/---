package com.ornateblocks.block;

import com.ornateblocks.OrnateBlocksMod;
import net.fabricmc.fabric.api.item.v1.FabricItemSettings;
import net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroup;
import net.fabricmc.fabric.api.object.builder.v1.block.FabricBlockSettings;
import net.minecraft.block.Block;
import net.minecraft.block.Blocks;
import net.minecraft.item.BlockItem;
import net.minecraft.item.ItemGroup;
import net.minecraft.item.ItemStack;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.sound.BlockSoundGroup;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

import java.util.ArrayList;
import java.util.List;

public class ModBlocks {
    public static final int[] STYLE_IDS = new int[]{1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 13, 14, 15, 16, 17, 19, 20, 21, 23, 25, 26, 27, 28, 29, 30, 31, 33, 34, 35, 36, 38, 39, 40, 44, 45, 47, 48, 50, 51, 52, 53, 59, 61, 62, 65, 67, 68, 70, 71, 73, 76, 79, 80, 81, 84, 85, 88, 89, 90, 93, 94, 95, 99, 100, 101, 102, 105, 109, 110, 114, 116, 119, 120, 122, 125, 130, 131, 132, 133, 134, 138, 141, 147, 149, 151, 152, 155, 157, 158, 167, 170, 175, 180, 181, 182, 184, 185, 186, 187, 190, 191, 201, 204, 207, 218, 235, 236, 237, 242, 248, 252, 256, 261, 264, 269, 272, 280, 303, 315, 320, 321, 325, 333, 335, 337, 340, 345, 362, 368, 371, 373, 384, 385, 390, 394, 395, 401, 405, 407, 410, 411, 426, 429, 436, 438, 441, 443, 473, 474, 475, 486, 493, 509, 520, 524, 532, 537, 539, 541, 543, 554, 555, 556, 560, 571, 578, 588, 590, 615, 625, 628, 630, 640, 645, 700, 705, 716, 717, 724, 728, 730};
    public static final List<Block> ALL_BLOCKS = new ArrayList<>();
    public static final List<Block> GLASS_BLOCKS = new ArrayList<>();

    public static void registerAll() {
        for (int i : STYLE_IDS) {
            String base = String.format("style_%03d", i);
            registerBlock(base + "_tile", new Block(FabricBlockSettings.copyOf(Blocks.WHITE_WOOL).strength(1.2f).sounds(BlockSoundGroup.WOOL)));
            registerBlock(base + "_frieze", new Block(FabricBlockSettings.copyOf(Blocks.WHITE_WOOL).strength(1.2f).sounds(BlockSoundGroup.WOOL)));
        }

        ItemGroup group = FabricItemGroup.builder()
                .icon(() -> new ItemStack(ALL_BLOCKS.get(0)))
                .displayName(Text.translatable("itemGroup.ornateblocks.main"))
                .entries((displayContext, entries) -> {
                    for (Block block : ALL_BLOCKS) {
                        entries.add(block);
                    }
                })
                .build();

        Registry.register(Registries.ITEM_GROUP, new Identifier(OrnateBlocksMod.MOD_ID, "main"), group);
    }

    private static Block registerBlock(String name, Block block) {
        Identifier id = new Identifier(OrnateBlocksMod.MOD_ID, name);
        Registry.register(Registries.BLOCK, id, block);
        Registry.register(Registries.ITEM, id, new BlockItem(block, new FabricItemSettings()));
        ALL_BLOCKS.add(block);
        return block;
    }
}
