# Ajoute au projet Xcode la cible de l'essai des achats — seulement dans la
# copie de la compilation automatique : le projet versionné, celui qui part à
# l'App Store, ne la connaît pas.
#
#     ruby outils/ios/achats/cible.rb magasin/ios/App/App.xcodeproj
#
# L'essai (EssaiDesAchats.swift) tourne DANS l'application (« hosted tests ») :
# le magasin d'essai d'Apple (Achats.storekit) y répond à la place de l'App Store.
require 'xcodeproj'

projet = Xcodeproj::Project.open(ARGV.fetch(0))
ici = File.expand_path(__dir__)
app = projet.targets.find { |t| t.name == 'App' } or abort 'cible App introuvable'

essai = projet.new_target(:unit_test_bundle, 'Achats', :ios, '17.0')
essai.add_dependency(app)
groupe = projet.main_group.new_group('Achats', ici, :absolute)
essai.source_build_phase.add_file_reference(groupe.new_file(File.join(ici, 'EssaiDesAchats.swift')))
essai.resources_build_phase.add_file_reference(groupe.new_file(File.join(ici, 'Achats.storekit')))
essai.build_configurations.each do |c|
  c.build_settings.merge!(
    'TEST_HOST' => '$(BUILT_PRODUCTS_DIR)/App.app/App',
    'BUNDLE_LOADER' => '$(TEST_HOST)',
    'PRODUCT_BUNDLE_IDENTIFIER' => 'fr.mongaillard.ruleofthumb.essais',
    'PRODUCT_NAME' => '$(TARGET_NAME)',
    'GENERATE_INFOPLIST_FILE' => 'YES',
    'SWIFT_VERSION' => '5.0',
    'TARGETED_DEVICE_FAMILY' => '1',
    'IPHONEOS_DEPLOYMENT_TARGET' => '17.0'
  )
end
projet.save

plan = Xcodeproj::XCScheme.new
plan.add_build_target(app)
plan.add_test_target(essai)
plan.set_launch_target(app)
plan.save_as(projet.path, 'Achats', true)
puts "Cible « Achats » ajoutée à #{projet.path}"
